from ncs.cyberrange.twin import CyberTwin
from ncs.cyberrange.attacker import AutonomousAttacker

def test_twin_has_topology():
    t = CyberTwin()
    assert "gw" in t.g.nodes
    assert t.crown_jewel == "db1"

def test_attacker_reaches_crown_jewel():
    t = CyberTwin()
    a = AutonomousAttacker(t)
    result = a.run(max_steps=20)
    assert result["final_state"]["crown_jewel_reached"] is True
