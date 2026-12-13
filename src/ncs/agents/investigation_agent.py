"""Tier-2: fuse signals, compute novelty, emit ThreatVerdict."""
from ncs.agents.base import Agent
from ncs.core.events import RiskSignal, ThreatVerdict, Severity
from ncs.fusion.attention_fusion import AttentionFusion
from ncs.fusion.novelty import NoveltyCalibrator

class InvestigationAgent(Agent):
    name = "investigation"
    def __init__(self, novelty_threshold: float = 0.55):
        self.fusion = AttentionFusion()
        self.novelty = NoveltyCalibrator(threshold=novelty_threshold)

    def _severity(self, score: float, novelty: float) -> Severity:
        adj = score + 0.3 * novelty
        if adj >= 0.85: return Severity.CRITICAL
        if adj >= 0.65: return Severity.HIGH
        if adj >= 0.45: return Severity.MEDIUM
        if adj >= 0.25: return Severity.LOW
        return Severity.INFO

    async def handle(self, signals: list[RiskSignal]) -> ThreatVerdict | None:
        if not signals:
            return None
        fused, attribution = self.fusion.fuse(signals)
        feat = self.novelty._featurize(fused, attribution, len(signals))
        nov = self.novelty.novelty(feat)
        self.novelty.update(feat)
        sev = self._severity(fused, nov)
        explanation = (
            f"fused_risk={fused:.2f} novelty={nov:.2f} "
            f"top_modality={max(attribution, key=attribution.get)} "
            f"signals={len(signals)}"
        )
        return ThreatVerdict(
            event_ids=[s.event_id for s in signals],
            severity=sev, score=fused, novelty=nov,
            explanation=explanation, modality_attribution=attribution,
        )
