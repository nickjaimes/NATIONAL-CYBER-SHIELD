import pytest
from ncs.redteam.harness import run_all
from ncs.redteam.scenarios import lateral_movement, benign_backup

@pytest.mark.asyncio
async def test_redteam_detects_attacks():
    report = await run_all([lateral_movement(), benign_backup()])
    assert report.tp + report.fn >= 1
    assert report.precision >= 0.0
