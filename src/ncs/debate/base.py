from __future__ import annotations
from dataclasses import dataclass, field
from typing import Protocol
from ncs.core.events import ThreatVerdict, RiskSignal


@dataclass
class DebatePosition:
    agent_id: str
    verdict: str                      # "attack" | "benign" | "uncertain"
    confidence: float
    rationale: str
    action: str | None = None
    embedding: list[float] = field(default_factory=list)


class DebateAgent(Protocol):
    id: str
    async def argue(self, verdict: ThreatVerdict, signals: list[RiskSignal],
                    prior: list[DebatePosition] | None = None) -> DebatePosition: ...
