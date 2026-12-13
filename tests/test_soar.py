from ncs.soar.base import soar_payload, sign
from ncs.core.events import ThreatVerdict, RiskSignal, Modality, Severity

def test_soar_payload_has_mitre_and_evidence():
    v = ThreatVerdict(event_ids=["e1"], severity=Severity.HIGH, score=0.8,
                      novelty=0.2, explanation="test")
    s = RiskSignal(event_id="e1", modality=Modality.NETWORK, score=0.8, confidence=0.9)
    p = soar_payload(v, [s])
    assert "mitre_ttps" in p
    assert p["evidence"]["signals"][0]["modality"] == "network"

def test_sign_is_deterministic():
    assert sign(b"hello", "secret") == sign(b"hello", "secret")
