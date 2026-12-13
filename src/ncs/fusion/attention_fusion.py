"""Multi-head attention fusion over modality risk signals (numpy, no torch)."""
import numpy as np
from ncs.core.events import RiskSignal

class AttentionFusion:
    def __init__(self, embed_dim: int = 8, n_heads: int = 2):
        rng = np.random.default_rng(42)
        self.Wq = rng.normal(0, 0.1, (embed_dim, embed_dim))
        self.Wk = rng.normal(0, 0.1, (embed_dim, embed_dim))
        self.Wv = rng.normal(0, 0.1, (embed_dim, embed_dim))
        self.embed_dim, self.n_heads = embed_dim, n_heads

    def _embed(self, sig: RiskSignal) -> np.ndarray:
        v = np.zeros(self.embed_dim)
        v[0] = sig.score
        v[1] = sig.confidence
        v[2] = float(hash(sig.modality.value) % 100) / 100.0
        return v

    def fuse(self, signals: list[RiskSignal]) -> tuple[float, dict[str, float]]:
        if not signals:
            return 0.0, {}
        X = np.stack([self._embed(s) for s in signals])  # (n, d)
        Q, K, V = X @ self.Wq, X @ self.Wk, X @ self.Wv
        scores = Q @ K.T / np.sqrt(self.embed_dim)
        weights = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
        out = weights @ V
        # fused risk = attention-weighted mean of scores
        w = weights.mean(axis=0)
        fused = float(np.clip(np.dot(w, [s.score for s in signals]), 0.0, 1.0))
        attribution = {s.modality.value: float(wi) for s, wi in zip(signals, w)}
        return fused, attribution
