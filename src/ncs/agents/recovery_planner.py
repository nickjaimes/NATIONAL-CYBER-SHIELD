"""Tier-3a: propose high-level recovery actions from verdict + twin."""
from ncs.agents.base import Agent
from ncs.core.events import ThreatVerdict, Severity
from ncs.recovery.digital_twin import DigitalTwin

class RecoveryPlanner(Agent):
    name = "recovery_planner"
    def __init__(self, twin: DigitalTwin):
        self.twin = twin

    async def handle(self, verdict: ThreatVerdict) -> dict:
        actions = []
        if verdict.severity in (Severity.HIGH, Severity.CRITICAL):
            actions.append({"action": "isolate_affected_hosts",
                            "params": {"reason": verdict.explanation}})
        if verdict.severity == Severity.CRITICAL:
            actions.append({"action": "restore_from_verified_pit",
                            "params": {"target": "latest_clean"}})
        # simulate in twin
        sim = await self.twin.simulate(actions)
        return {
            "verdict_id": verdict.verdict_id,
            "actions": actions,
            "twin_simulation": sim,
            "risk_score": verdict.score,
            "novelty": verdict.novelty,
        }
