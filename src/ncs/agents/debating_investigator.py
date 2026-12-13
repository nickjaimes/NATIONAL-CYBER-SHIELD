"""V3 investigator: V2 fusion + multi-agent debate consensus."""
from ncs.agents.base import Agent
from ncs.agents.investigation_agent import InvestigationAgent
from ncs.debate.orchestrator import DebateOrchestrator
from ncs.core.events import RiskSignal, ThreatVerdict, Severity


class DebatingInvestigatorAgent(Agent):
    name = "debating_investigator"

    def __init__(self):
        self.fusion = InvestigationAgent()
        self.debate = DebateOrchestrator()

    async def handle(self, signals: list[RiskSignal]) -> tuple[ThreatVerdict, str] | None:
        verdict = await self.fusion.handle(signals)
        if verdict is None:
            return None
        # skip debate for clear-cut INFO verdicts (cost control)
        if verdict.severity == Severity.INFO:
            return verdict, "INFO — no debate."
        consensus = await self.debate.debate(verdict, signals)
        narrative = (
            f"**Debate consensus:** {consensus.verdict} "
            f"(confidence={consensus.confidence:.2f})\n\n"
            f"**Winning rationale:** {consensus.rationale}\n\n"
            f"**Recommended action:** {consensus.action or 'monitor'}"
        )
        # if debate disagrees strongly, demote severity
        if consensus.verdict == "benign" and consensus.confidence > 0.7:
            verdict.severity = Severity.LOW
        verdict.explanation = f"{verdict.explanation}\n\n{narrative}"
        return verdict, narrative
