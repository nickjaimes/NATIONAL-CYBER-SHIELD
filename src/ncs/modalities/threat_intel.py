from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

IOC_SAMPLE = {"10.0.1.13", "10.0.2.15", "powershell", "AttachPolicy"}

class ThreatIntelProcessor(ModalityProcessor):
    name = "threat_intel"
    def score(self, event: RawEvent) -> RiskSignal:
        hits = [str(v) for v in event.payload.values() if str(v) in IOC_SAMPLE]
        risk = min(1.0, 0.5 * len(hits))
        return RiskSignal(event_id=event.id, modality=Modality.THREAT_INTEL,
                          score=risk, confidence=0.9 if hits else 0.3,
                          reason=f"ioc_hits={hits}")
