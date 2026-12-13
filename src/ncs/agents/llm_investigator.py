"""Tier-2 investigator with LLM synthesis + graceful fallback."""
import asyncio
import os
from ncs.agents.base import Agent
from ncs.agents.investigation_agent import InvestigationAgent
from ncs.core.events import ThreatVerdict, RiskSignal, Severity
from ncs.llm.base import LLMProvider, SYSTEM_PROMPT, build_user_prompt
from ncs.llm.fallback import FallbackReasoner
from ncs.llm.ollama_provider import OllamaProvider
from ncs.llm.openai_provider import OpenAICompatibleProvider
from ncs.core.logging import get_logger

log = get_logger("agent.llm_investigator")


def _pick_provider() -> LLMProvider:
    kind = os.getenv("NCS_LLM_PROVIDER", "auto").lower()
    if kind == "ollama":
        return OllamaProvider(
            base_url=os.getenv("NCS_OLLAMA_URL", "http://localhost:11434"),
            model=os.getenv("NCS_OLLAMA_MODEL", "llama3.1:8b"),
        )
    if kind in ("openai", "vllm"):
        return OpenAICompatibleProvider(
            base_url=os.getenv("NCS_LLM_BASE_URL", "https://api.openai.com/v1"),
            api_key=os.getenv("NCS_LLM_API_KEY", ""),
            model=os.getenv("NCS_LLM_MODEL", "gpt-4o-mini"),
        )
    # auto: try ollama, fall back gracefully
    return FallbackReasoner()


class LLMInvestigatorAgent(Agent):
    name = "llm_investigator"

    def __init__(self, provider: LLMProvider | None = None, timeout_s: float = 20.0):
        self.fusion_investigator = InvestigationAgent()
        self.provider = provider or _pick_provider()
        self.timeout_s = timeout_s

    async def _analyze(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> str:
        if verdict.severity == Severity.INFO:
            return "INFO verdict — no LLM invocation (cost control)."
        prompt = build_user_prompt(verdict, signals)
        try:
            return await asyncio.wait_for(
                self.provider.complete(SYSTEM_PROMPT, prompt), timeout=self.timeout_s
            )
        except Exception as e:
            log.warning("llm_fallback", err=str(e), provider=self.provider.name)
            return await FallbackReasoner().complete(SYSTEM_PROMPT, prompt)

    async def handle(self, signals: list[RiskSignal]) -> tuple[ThreatVerdict, str] | None:
        verdict = await self.fusion_investigator.handle(signals)
        if verdict is None:
            return None
        narrative = await self._analyze(verdict, signals)
        verdict.explanation = f"{verdict.explanation}\n\n{narrative}"
        return verdict, narrative
