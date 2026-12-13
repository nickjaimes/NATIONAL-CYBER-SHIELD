"""Red-team harness: runs scenarios end-to-end, computes precision/recall."""
from __future__ import annotations
from dataclasses import dataclass, field
from ncs.redteam.scenarios import Scenario, ALL
from ncs.recovery.orchestrator import Orchestrator
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.vault import ImmutableVault
from ncs.core.events import Severity
from ncs.core.logging import get_logger

log = get_logger("redteam")

SEV_ORDER = {s.value: i for i, s in enumerate(
    [Severity.INFO, Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.CRITICAL])}


@dataclass
class ScenarioResult:
    name: str
    expected: str
    observed: str
    matched: bool
    actions_taken: int
    max_score: float
    max_novelty: float


@dataclass
class HarnessReport:
    results: list[ScenarioResult] = field(default_factory=list)
    tp: int = 0; fp: int = 0; tn: int = 0; fn: int = 0

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 0.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 0.0

    def summary(self) -> dict:
        return {
            "precision": round(self.precision, 3),
            "recall": round(self.recall, 3),
            "tp": self.tp, "fp": self.fp, "tn": self.tn, "fn": self.fn,
            "results": [r.__dict__ for r in self.results],
        }


async def run_scenario(orch: Orchestrator, scn: Scenario) -> ScenarioResult:
    severities, scores, novelties, actions = [], [], [], 0
    for ev in scn.events:
        result = await orch.process(ev)
        v = result.get("verdict")
        if v:
            severities.append(v["severity"])
            scores.append(v["score"])
            novelties.append(v["novelty"])
            actions += sum(1 for r in result["execution"]["results"]
                           if r["status"] == "executed")
    observed = max(severities, key=lambda s: SEV_ORDER.get(s, 0)) if severities else "info"
    matched = SEV_ORDER.get(observed, 0) >= SEV_ORDER.get(scn.expected_severity, 0)
    return ScenarioResult(
        name=scn.name, expected=scn.expected_severity, observed=observed,
        matched=matched, actions_taken=actions,
        max_score=max(scores) if scores else 0.0,
        max_novelty=max(novelties) if novelties else 0.0,
    )


async def run_all(scenarios: list[Scenario] | None = None) -> HarnessReport:
    scenarios = scenarios or [f() for f in ALL]
    vault = ImmutableVault("./data/vault_rt")
    orch = Orchestrator(vault, DigitalTwin())
    report = HarnessReport()
    for scn in scenarios:
        r = await run_scenario(orch, scn)
        report.results.append(r)
        is_attack = scn.expected_severity not in ("info", "low")
        detected = r.observed not in ("info", "low")
        if is_attack and detected: report.tp += 1
        elif is_attack and not detected: report.fn += 1
        elif not is_attack and detected: report.fp += 1
        else: report.tn += 1
        log.info("scenario", name=r.name, expected=r.expected,
                 observed=r.observed, matched=r.matched)
    return report
