import pytest
from ncs.core.events import RawEvent, Modality
from ncs.agents.detection_agent import DetectionAgent
from ncs.agents.investigation_agent import InvestigationAgent

@pytest.mark.asyncio
async def test_pipeline_emits_verdict():
    ev = RawEvent(source="test", modality=Modality.NETWORK,
                  payload={"src": "10.0.1.13", "dst": "10.0.2.15", "port": 443, "bytes": 100})
    det = DetectionAgent()
    inv = InvestigationAgent()
    sigs = await det.handle(ev)
    verdict = await inv.handle(sigs)
    assert verdict is not None
    assert 0 <= verdict.score <= 1
