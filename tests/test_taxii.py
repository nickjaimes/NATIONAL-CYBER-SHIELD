from ncs.taxii.stix_builder import verdict_to_stix
from ncs.core.events import ThreatVerdict, RiskSignal, Modality, Severity

def test_stix_bundle_shape():
    v = ThreatVerdict(event_ids=["e1"], severity=Severity.HIGH,
                      score=0.8, novelty=0.2, explanation="test")
    s = RiskSignal(event_id="e1", modality=Modality.NETWORK, score=0.8, confidence=0.9)
    bundle = verdict_to_stix(v, [s])
    assert bundle["type"] == "bundle"
    assert bundle["objects"][0]["type"] == "indicator"
    assert bundle["objects"][0]["spec_version"] == "2.1"
