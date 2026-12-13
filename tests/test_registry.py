from ncs.registry.mlflow_client import ModelRegistry
from ncs.registry.promoter import Promoter

def test_registry_falls_back_gracefully():
    r = ModelRegistry(tracking_uri="http://localhost:9999")
    path = r.resolve("payload_vit")
    assert isinstance(path, str)

def test_promoter_gates_have_thresholds():
    p = Promoter()
    assert "payload_vit" in p.GATES
    assert p.GATES["payload_vit"]["min_accuracy"] > 0.9
