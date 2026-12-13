"""Graph-based network anomaly scoring using node degree centrality deviation."""
import networkx as nx
from collections import defaultdict
from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

class NetworkGraphProcessor(ModalityProcessor):
    name = "network_graph"

    def __init__(self, window: int = 500):
        self.window = window
        self.g = nx.DiGraph()
        self.edges: list[tuple] = []

    def _update(self, src: str, dst: str):
        self.g.add_edge(src, dst)
        self.edges.append((src, dst))
        if len(self.edges) > self.window:
            old = self.edges.pop(0)
            if not any(e == old for e in self.edges):
                self.g.remove_edge(*old)

    def score(self, event: RawEvent) -> RiskSignal:
        src, dst = event.payload["src"], event.payload["dst"]
        self._update(src, dst)
        if self.g.number_of_nodes() < 5:
            return RiskSignal(event_id=event.id, modality=Modality.NETWORK,
                              score=0.0, confidence=0.2, reason="cold-start")
        try:
            centrality = nx.degree_centrality(self.g)
            c = centrality.get(dst, 0.0)
            # high centrality dst = possible C2 hub
            risk = min(1.0, c * 3.0)
            return RiskSignal(event_id=event.id, modality=Modality.NETWORK,
                              score=risk, confidence=0.8,
                              reason=f"dst_centrality={c:.3f}")
        except Exception as e:
            return RiskSignal(event_id=event.id, modality=Modality.NETWORK,
                              score=0.0, confidence=0.1, reason=str(e))
