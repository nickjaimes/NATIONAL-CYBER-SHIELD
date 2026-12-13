from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

class IdentityProcessor(ModalityProcessor):
    name = "identity"
    def score(self, event: RawEvent) -> RiskSignal:
        p = event.payload
        posture = float(p.get("posture_score", 1.0))
        risky_user = p.get("user") in {"admin", "root"}
        risky_proc = p.get("process") in {"powershell", "curl"} and risky_user
        risk = (1 - posture) * 0.5 + (0.4 if risky_proc else 0.0)
        return RiskSignal(event_id=event.id, modality=Modality.IDENTITY,
                          score=min(1.0, risk), confidence=0.8,
                          reason=f"posture={posture} user={p.get('user')}")
