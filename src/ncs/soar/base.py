from __future__ import annotations
import hashlib, hmac, json, time
from abc import ABC, abstractmethod
from ncs.core.events import ThreatVerdict, RiskSignal


class SOARSink(ABC):
    name: str
    @abstractmethod
    async def push_incident(self, verdict: ThreatVerdict,
                            signals: list[RiskSignal]) -> dict: ...
    async def pull_callback(self) -> dict | None:
        return None


def sign(body: bytes, secret: str) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def soar_payload(verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
    return {
        "incident_id": f"ncs-{verdict.verdict_id[:12]}",
        "severity": verdict.severity.value,
        "risk_score": verdict.score,
        "novelty": verdict.novelty,
        "mitre_ttps": ["T1021", "T1071"] if verdict.score > 0.6 else ["T1078"],
        "evidence": {
            "modality_attribution": verdict.modality_attribution,
            "signals": [{"modality": s.modality.value, "score": s.score,
                         "reason": s.reason} for s in signals],
        },
        "explanation": verdict.explanation,
        "timestamp": time.time(),
    }
