"""Zero-trust action gate: decides auto vs. human-gated execution."""
class PolicyGate:
    def __init__(self, auto_max_risk: float = 0.35, allow_auto_actions: set | None = None):
        self.auto_max_risk = auto_max_risk
        self.allow_auto = allow_auto_actions or {"isolate_affected_hosts"}

    def evaluate(self, plan: dict, action: dict) -> dict:
        risk = plan.get("risk_score", 1.0)
        novelty = plan.get("novelty", 1.0)
        name = action["action"]
        if name not in self.allow_auto:
            return {"decision": "human", "reason": f"{name} requires human approval"}
        if risk > self.auto_max_risk:
            return {"decision": "human", "reason": f"risk {risk:.2f} > auto_max {self.auto_max_risk}"}
        if novelty > 0.7:
            return {"decision": "human", "reason": "high novelty requires human review"}
        return {"decision": "auto", "reason": "policy satisfied"}
