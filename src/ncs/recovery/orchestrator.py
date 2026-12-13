from ncs.agents.detection_agent import DetectionAgent
from ncs.agents.debating_investigator import DebatingInvestigatorAgent
from ncs.agents.recovery_planner import RecoveryPlanner
from ncs.agents.executor import Executor
from ncs.core.events import RawEvent
from ncs.policy.gate import PolicyGate
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.vault import ImmutableVault
from ncs.compliance.audit import AuditLog
from ncs.siem.base import SIEMSink
from ncs.soar.base import SOARSink
from ncs.core.logging import get_logger

log = get_logger("orchestrator.v3")


class OrchestratorV3:
    def __init__(self, vault: ImmutableVault, twin: DigitalTwin,
                 siem: list[SIEMSink] | None = None,
                 soar: list[SOARSink] | None = None,
                 audit: AuditLog | None = None):
        self.detection = DetectionAgent()
        self.investigation = DebatingInvestigatorAgent()   # ← V3 swap
        self.planner = RecoveryPlanner(twin)
        self.gate = PolicyGate()
        self.executor = Executor(self.gate)
        self.siem = siem or []
        self.soar = soar or []
        self.audit = audit or AuditLog("./data/audit.log")
        self.verdicts = []

    async def process(self, event: RawEvent) -> dict:
        signals = await self.detection.handle(event)
        result = await self.investigation.handle(signals)
        if result is None:
            return {"event_id": event.id, "status": "no_action"}
        verdict, narrative = result
        self.verdicts.append(verdict)
        self.audit.append("verdict", verdict.model_dump())

        # SIEM fan-out (V2)
        for sink in self.siem:
            try:
                await sink.emit(verdict, signals)
            except Exception as e:
                log.warning("siem_failed", sink=sink.name, err=str(e))

        # SOAR fan-out (V3) — only for HIGH/CRITICAL
        if verdict.severity.value in ("high", "critical"):
            for sink in self.soar:
                try:
                    await sink.push_incident(verdict, signals)
                except Exception as e:
                    log.warning("soar_failed", sink=sink.name, err=str(e))

        plan = await self.planner.handle(verdict)
        execution = await self.executor.handle(plan)
        for r in execution["results"]:
            self.audit.append(f"action_{r['status']}", {"action": r["action"]})

        return {"verdict": verdict.model_dump(), "plan": plan, "execution": execution}


# Compatibility alias (declared wiring addition, Dec 13, 2026): api/state.py and
# redteam/harness.py import the name `Orchestrator`; V3 renames the class to
# OrchestratorV3, so the alias keeps those importers working unchanged.
Orchestrator = OrchestratorV3
