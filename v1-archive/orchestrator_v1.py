"""End-to-end pipeline: events → verdict → plan → execute."""
from ncs.agents.detection_agent import DetectionAgent
from ncs.agents.investigation_agent import InvestigationAgent
from ncs.agents.recovery_planner import RecoveryPlanner
from ncs.agents.executor import Executor
from ncs.core.events import RawEvent
from ncs.policy.gate import PolicyGate
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.vault import ImmutableVault
from ncs.core.logging import get_logger

log = get_logger("orchestrator")

class Orchestrator:
    def __init__(self, vault: ImmutableVault, twin: DigitalTwin):
        self.detection = DetectionAgent()
        self.investigation = InvestigationAgent()
        self.planner = RecoveryPlanner(twin)
        self.gate = PolicyGate()
        self.executor = Executor(self.gate)
        self.verdicts = []

    async def process(self, event: RawEvent) -> dict:
        signals = await self.detection.handle(event)
        verdict = await self.investigation.handle(signals)
        if verdict is None:
            return {"event_id": event.id, "status": "no_action"}
        self.verdicts.append(verdict)
        plan = await self.planner.handle(verdict)
        result = await self.executor.handle(plan)
        log.info("pipeline_done", verdict_id=verdict.verdict_id,
                 severity=verdict.severity.value, actions=len(plan["actions"]))
        return {"verdict": verdict.model_dump(), "plan": plan, "execution": result}
