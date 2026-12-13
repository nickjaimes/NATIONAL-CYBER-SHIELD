"""Tier-1: per-modality scoring, emits RiskSignals."""
from ncs.agents.base import Agent
from ncs.core.events import RawEvent, RiskSignal
from ncs.modalities.network_graph import NetworkGraphProcessor
from ncs.modalities.payload_image import PayloadImageProcessor
from ncs.modalities.log_text import LogTextProcessor
from ncs.modalities.identity import IdentityProcessor
from ncs.modalities.threat_intel import ThreatIntelProcessor

class DetectionAgent(Agent):
    name = "detection"
    def __init__(self):
        self.processors = [
            NetworkGraphProcessor(),
            PayloadImageProcessor(),
            LogTextProcessor(),
            IdentityProcessor(),
            ThreatIntelProcessor(),
        ]

    async def handle(self, event: RawEvent) -> list[RiskSignal]:
        # run all processors; only those matching modality or global
        out = []
        for p in self.processors:
            try:
                sig = p.score(event)
                if sig.score > 0.05:
                    out.append(sig)
            except Exception:
                continue
        return out
