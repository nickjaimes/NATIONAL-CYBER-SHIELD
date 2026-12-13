from __future__ import annotations
from abc import ABC, abstractmethod
from ncs.core.events import ThreatVerdict, RiskSignal


class SIEMSink(ABC):
    name: str
    @abstractmethod
    async def emit(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> bool: ...


def to_ecs(verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
    """Elastic Common Schema-style event."""
    return {
        "@timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "event": {
            "kind": "alert",
            "category": ["intrusion_detection"],
            "severity": int(verdict.score * 100),
            "risk_score": verdict.score,
            "novelty": verdict.novelty,
        },
        "rule": {"name": f"ncs-{verdict.severity.value}", "uuid": verdict.verdict_id},
        "threat": {
            "indicator": [s.reason for s in signals],
            "framework": "MITRE ATT&CK",
        },
        "ncs": {
            "modality_attribution": verdict.modality_attribution,
            "event_ids": verdict.event_ids,
            "explanation": verdict.explanation,
        },
        "message": verdict.explanation,
    }
