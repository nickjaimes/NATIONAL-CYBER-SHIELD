from __future__ import annotations
from typing import Protocol
from ncs.core.events import ThreatVerdict, RiskSignal


class LLMProvider(Protocol):
    name: str
    async def complete(self, system: str, user: str, *, max_tokens: int = 400) -> str: ...


SYSTEM_PROMPT = """You are a senior SOC analyst reviewing an AI-generated cyber threat verdict.
Given the signals and verdict below, produce a concise, actionable analysis with:
1. **Assessment** (1-2 sentences): is this likely a real threat?
2. **Evidence**: which modalities drove the verdict and why.
3. **Recommended action**: concrete next step (isolate, monitor, restore, ignore).
4. **Confidence**: low/medium/high and why.

Be terse. No filler. If novelty is high, flag it as possible zero-day.
"""


def build_user_prompt(verdict: ThreatVerdict, signals: list[RiskSignal]) -> str:
    lines = [
        f"VERDICT: severity={verdict.severity.value} score={verdict.score:.2f} "
        f"novelty={verdict.novelty:.2f}",
        f"Modality attribution: {verdict.modality_attribution}",
        "SIGNALS:",
    ]
    for s in signals:
        lines.append(f"- {s.modality.value}: score={s.score:.2f} "
                     f"conf={s.confidence:.2f} reason={s.reason}")
    return "\n".join(lines)
