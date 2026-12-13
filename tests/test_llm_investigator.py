import pytest
from ncs.core.events import RiskSignal, Modality
from ncs.agents.llm_investigator import LLMInvestigatorAgent
from ncs.llm.fallback import FallbackReasoner

@pytest.mark.asyncio
async def test_llm_investigator_uses_fallback():
    agent = LLMInvestigatorAgent(provider=FallbackReasoner())
    signals = [
        RiskSignal(event_id="1", modality=Modality.NETWORK, score=0.9, confidence=0.9),
        RiskSignal(event_id="2", modality=Modality.THREAT_INTEL, score=0.7, confidence=0.9),
    ]
    result = await agent.handle(signals)
    assert result is not None
    verdict, narrative = result
    assert "Assessment" in narrative
    assert verdict.score >= 0.0
