"""ReAct red agent: plan → act (sandboxed) → observe TTD → synthesize heuristic."""
from __future__ import annotations
import asyncio, re, time
from dataclasses import dataclass, field
from ncs.core.events import RawEvent, Modality
from ncs.redteam.scenarios import Scenario


FATAL_OS_BLOCKLIST = {
    "rm -rf /", ":(){ :|:& };:", "dd if=/dev/zero of=/dev/sda",
    "shutdown -h now", "format c:", "mkfs.ext4 /dev/sda",
}


def is_safe(command: str) -> bool:
    low = command.lower()
    return not any(bad in low for bad in FATAL_OS_BLOCKLIST)


@dataclass
class RedStep:
    thought: str
    action: str
    observation: str
    ttd: float = 0.0


@dataclass
class RedReport:
    scenario_name: str
    steps: list[RedStep] = field(default_factory=list)
    detected: bool = False
    ttd: float = 0.0
    synthesized_rule: str | None = None


class AutonomousRedAgent:
    """Deterministic ReAct loop (LLM-swappable via `planner`)."""

    def __init__(self, name: str = "red-1"):
        self.name = name

    def _plan(self, scenario: Scenario, history: list[RedStep]) -> str:
        # deterministic planning: replay scenario events, escalating
        return f"emit_{len(history)}"

    def _act(self, command: str, scenario: Scenario, idx: int) -> str:
        if not is_safe(command):
            return "BLOCKED_BY_FATAL_OS_BLOCKLIST"
        if idx < len(scenario.events):
            return f"emitted {scenario.events[idx].modality.value} event"
        return "noop"

    def _synthesize_rule(self, scenario: Scenario, ttd: float) -> str:
        """Generate a heuristic rule that would have caught this scenario."""
        mods = {e.modality.value for e in scenario.events}
        return (
            f"rule ncs-auto-{scenario.name} {{ "
            f"modalities = {sorted(mods)}; "
            f"threshold = 0.55; "
            f"comment = 'auto-synthesized after TTD={ttd:.2f}s'; }}"
        )

    async def run(self, scenario: Scenario, detector) -> RedReport:
        report = RedReport(scenario_name=scenario.name)
        start = time.time()
        for idx, ev in enumerate(scenario.events):
            thought = self._plan(scenario, report.steps)
            action = self._act(f"emit_{idx}", scenario, idx)
            # feed to detector; check if any verdict escalated
            signals = await detector.handle(ev)
            detected_now = any(s.score > 0.5 for s in signals)
            ttd = (time.time() - start) if detected_now and not report.detected else 0.0
            if detected_now and not report.detected:
                report.detected = True
                report.ttd = ttd
            report.steps.append(RedStep(thought, action, f"signals={len(signals)}", ttd))
            await asyncio.sleep(0.01)
        if not report.detected:
            report.ttd = time.time() - start
        report.synthesized_rule = self._synthesize_rule(scenario, report.ttd)
        return report
