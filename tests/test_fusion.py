from ncs.core.events import RiskSignal, Modality
from ncs.fusion.attention_fusion import AttentionFusion

def test_fusion_returns_attribution():
    sigs = [
        RiskSignal(event_id="1", modality=Modality.NETWORK, score=0.9, confidence=0.8),
        RiskSignal(event_id="2", modality=Modality.LOG, score=0.2, confidence=0.5),
    ]
    fused, attr = AttentionFusion().fuse(sigs)
    assert 0.0 <= fused <= 1.0
    assert "network" in attr and "log" in attr
