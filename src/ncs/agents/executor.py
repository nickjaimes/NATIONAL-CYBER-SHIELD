"""Tier-3b: run actions through policy gate, then execute (simulated)."""
from ncs.agents.base import Agent
from ncs.policy.gate import PolicyGate
from ncs.core.logging import get_logger

log = get_logger("agent.executor")

class Executor(Agent):
    name = "executor"
    def __init__(self, gate: PolicyGate, auto_max_risk: float = 0.35):
        self.gate = gate
        self.auto_max_risk = auto_max_risk
        self.executed: list[dict] = []

    async def handle(self, plan: dict) -> dict:
        results = []
        for action in plan["actions"]:
            decision = self.gate.evaluate(plan, action)
            if decision["decision"] == "auto":
                # simulated execution
                results.append({"action": action, "status": "executed", "gate": decision})
                self.executed.append(action)
                log.info("executed", action=action["action"])
            else:
                results.append({"action": action, "status": "queued_for_human", "gate": decision})
        return {"plan_id": plan["verdict_id"], "results": results}
