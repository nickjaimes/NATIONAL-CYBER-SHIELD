import pytest
from ncs.redteam.autonomous import AutonomousRedAgent, is_safe
from ncs.redteam.scenarios import lateral_movement
from ncs.agents.detection_agent import DetectionAgent

def test_blocklist_blocks_destructive():
    assert not is_safe("rm -rf /")
    assert is_safe("emit_0")

@pytest.mark.asyncio
async def test_red_agent_produces_ttd_and_rule():
    agent = AutonomousRedAgent()
    report = await agent.run(lateral_movement(), DetectionAgent())
    assert report.ttd >= 0.0
    assert "rule ncs-auto-lateral_movement" in report.synthesized_rule
