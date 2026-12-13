"""Graph Attention Network over flow graphs (2 layers)."""
from __future__ import annotations
import numpy as np
import networkx as nx
from collections import deque
from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False


class NumpyGAT:
    """2-layer GAT with hidden dim H, single head (multi-head equivalent via mean)."""
    def __init__(self, feat_dim: int = 4, hidden: int = 16, n_heads: int = 4):
        rng = np.random.default_rng(11)
        self.feat_dim, self.hidden, self.n_heads = feat_dim, hidden, n_heads
        self.W1 = rng.normal(0, 0.2, (feat_dim, hidden))
        self.a1_src = rng.normal(0, 0.2, (hidden,))
        self.a1_dst = rng.normal(0, 0.2, (hidden,))
        self.W2 = rng.normal(0, 0.2, (hidden, 1))
        self.a2_src = rng.normal(0, 0.2, (1,))
        self.a2_dst = rng.normal(0, 0.2, (1,))

    def _layer(self, X, edges, W, a_s, a_d):
        H = X @ W
        # scores for each edge
        scores = np.array([
            np.tanh(H[s] @ a_s + H[d] @ a_d) for s, d in edges
        ]) if edges else np.zeros(0)
        # softmax per destination node
        out = H.copy()
        for d in set(e[1] for e in edges):
            idx = [i for i, e in enumerate(edges) if e[1] == d]
            if not idx: continue
            s = scores[idx]
            s = np.exp(s - s.max()); s /= s.sum()
            agg = sum(w * H[edges[i][0]] for w, i in zip(s, idx))
            out[d] = agg
        return out

    def forward(self, feats: np.ndarray, edges: list[tuple[int, int]]) -> float:
        h1 = np.maximum(0, self._layer(feats, edges, self.W1, self.a1_src, self.a1_dst))
        out = self._layer(h1, edges, self.W2, self.a2_src, self.a2_dst)
        # risk = mean activation (higher for denser/high-degree subgraphs)
        return float(np.clip(np.tanh(out.mean()), 0.0, 1.0))


class NetworkGATProcessor(ModalityProcessor):
    name = "network_gat"

    def __init__(self, window: int = 500):
        self.window = window
        self.edges: deque = deque(maxlen=window)
        self.nodes: list[str] = []
        self.idx: dict[str, int] = {}
        self.model = NumpyGAT(feat_dim=4)

    def _node_features(self, src: str, dst: str, payload: dict) -> np.ndarray:
        def feat(h: str) -> np.ndarray:
            return np.array([
                float(h.split(".")[-1]) / 255.0,
                min(payload.get("bytes", 0) / 1e6, 1.0),
                payload.get("port", 0) / 65535.0,
                1.0 if payload.get("proto") == "udp" else 0.0,
            ])
        return np.stack([feat(src), feat(dst)])

    def score(self, event: RawEvent) -> RiskSignal:
        src, dst = event.payload["src"], event.payload["dst"]
        feats = self._node_features(src, dst, event.payload)
        # append edge
        for h in (src, dst):
            if h not in self.idx:
                self.idx[h] = len(self.nodes)
                self.nodes.append(h)
        self.edges.append((self.idx[src], self.idx[dst]))

        if len(self.nodes) < 4:
            return RiskSignal(event_id=event.id, modality=Modality.NETWORK,
                              score=0.0, confidence=0.2, reason="cold-start")

        # build feature matrix in node-index order (best-effort)
        fdim = 4
        X = np.zeros((len(self.nodes), fdim))
        # seed with last-seen feat for endpoints
        X[self.idx[src]] = feats[0]
        X[self.idx[dst]] = feats[1]
        risk = self.model.forward(X, list(self.edges))
        return RiskSignal(
            event_id=event.id, modality=Modality.NETWORK,
            score=risk, confidence=0.8,
            reason=f"gat_risk={risk:.3f} backend=numpy",
        )
