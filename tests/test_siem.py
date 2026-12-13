from ncs.siem.base import to_ecs
from ncs.core.events import ThreatVerdict, RiskSignal, Modality, Severity

def test_ecs_shape():
    v = ThreatVerdict(event_ids=["e1"], severity=Severity.HIGH,
                      score=0.8, novelty=0.3, explanation="test",
                      modality_attribution={"network": 0.7})
    s = RiskSignal(event_id="e1", modality=Modality.NETWORK, score=0.8, confidence=0.9)
    doc = to_ecs(v, [s])
    assert doc["event"]["kind"] == "alert"
    assert doc["rule"]["uuid"] == v.verdict_id
    assert "message" in doc
