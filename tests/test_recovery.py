import pytest
from ncs.recovery.vault import ImmutableVault
from ncs.recovery.digital_twin import DigitalTwin
from ncs.policy.gate import PolicyGate

def test_vault_immutable(tmp_path):
    v = ImmutableVault(str(tmp_path))
    h = v.put(b"hello", "test")
    assert v.get(h) == b"hello"
    assert h in [p["hash"] for p in v.list_points()]

@pytest.mark.asyncio
async def test_twin_simulation():
    t = DigitalTwin()
    sim = await t.simulate([{"action": "isolate_affected_hosts", "params": {}}])
    assert "isolated" in sim

def test_policy_gate_blocks_high_risk():
    gate = PolicyGate(auto_max_risk=0.3)
    d = gate.evaluate({"risk_score": 0.9, "novelty": 0.1},
                      {"action": "isolate_affected_hosts"})
    assert d["decision"] == "human"
