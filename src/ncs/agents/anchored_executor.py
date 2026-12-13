"""Executor that seals every action into the anchored audit chain."""
from ncs.agents.executor import Executor
from ncs.anchoring.sealed_audit import SealedAuditLog


class AnchoredExecutor(Executor):
    def __init__(self, gate, audit: SealedAuditLog, auto_max_risk: float = 0.35):
        super().__init__(gate, auto_max_risk)
        self.audit = audit

    async def handle(self, plan: dict) -> dict:
        result = await super().handle(plan)
        for r in result["results"]:
            self.audit.append(f"action_{r['status']}", {
                "action": r["action"],
                "gate": r["gate"],
                "plan_id": plan["verdict_id"],
            })
        return result
