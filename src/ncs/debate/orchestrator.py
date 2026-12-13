from __future__ import annotations
import os
from ncs.debate.base import DebatePosition
from ncs.debate.rollmas import LLMDebateAgent, negotiate
from ncs.core.events import ThreatVerdict, RiskSignal
from ncs.llm.fallback import FallbackReasoner
from ncs.llm.ollama_provider import OllamaProvider
from ncs.llm.openai_provider import OpenAICompatibleProvider


def _default_provider():
    kind = os.getenv("NCS_LLM_PROVIDER", "auto").lower()
    if kind == "ollama":
        return OllamaProvider(os.getenv("NCS_OLLAMA_URL", "http://localhost:11434"))
    if kind in ("openai", "vllm"):
        return OpenAICompatibleProvider(
            os.getenv("NCS_LLM_BASE_URL", "https://api.openai.com/v1"),
            os.getenv("NCS_LLM_API_KEY", ""),
            os.getenv("NCS_LLM_MODEL", "gpt-4o-mini"),
        )
    return FallbackReasoner()


class DebateOrchestrator:
    PERSONAS = [
        "aggressive threat hunter — assume compromise until proven otherwise",
        "conservative auditor — require strong evidence before action",
        "recovery engineer — prioritize safe, reversible restoration",
    ]

    def __init__(self, provider=None, rounds: int = 3):
        p = provider or _default_provider()
        self.agents = [
            LLMDebateAgent(f"agent-{i}", persona, p)
            for i, persona in enumerate(self.PERSONAS, 1)
        ]
        self.rounds = rounds

    async def debate(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> DebatePosition:
        positions: list[DebatePosition] = []
        for r in range(self.rounds):
            new_positions = []
            for agent in self.agents:
                pos = await agent.argue(verdict, signals, prior=positions or None)
                new_positions.append(pos)
            positions = new_positions
        return negotiate(positions, rounds=self.rounds)
