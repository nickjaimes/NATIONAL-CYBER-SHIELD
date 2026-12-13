"""V4 orchestrator — a real implementation of the V4 package's Section 6 sketch.

The package's `recovery/orchestrator.py (V4 additions)` section is a sketch,
not runnable code (see STUDY-NOTES-V4.md, finding g): it declares
`OrchestratorV4` with no base class yet calls `super().process()`, references
a `self.gate` its constructor never sets, and contains literal placeholders.
This module implements the sketch's *intent* without touching the working V3
file (`recovery/orchestrator.py`):

- `OrchestratorV4` subclasses `OrchestratorV3` (the sketch's unnamed parent).
- The executor is swapped for `AnchoredExecutor` over a `SealedAuditLog`, so
  every gated action is also sealed into the anchored hash chain.
- After the V3 pipeline runs, a verdict's STIX bundle is built with
  `verdict_to_stix`, published into the TAXII server's in-process `_objects`
  list, and a `stix_published` entry is sealed into the audit chain.

Declared deviations from the sketch (Dec 13, 2026):
1. The sealed log lives at `./data/audit_v4.log` with FileAnchor
   `./data/anchors_v4.jsonl` — NOT the sketch's `./data/audit.log`, which is
   the V2 compliance AuditLog's file; two different formats sharing one path
   would corrupt both.
2. The constructor keeps V3's `audit` parameter (the compliance AuditLog the
   V3 pipeline and `/admin/audit/verify` use) and takes the sealed log as a
   separate `sealed_audit` parameter/attribute, where the sketch reused the
   name `audit` for the SealedAuditLog.
3. `api/state.py` builds this class; `OrchestratorV3` remains importable and
   unchanged.
"""
from ncs.recovery.orchestrator import OrchestratorV3
from ncs.anchoring.sealed_audit import SealedAuditLog
from ncs.anchoring.anchor import FileAnchor
from ncs.agents.anchored_executor import AnchoredExecutor
from ncs.core.events import ThreatVerdict
from ncs.taxii.stix_builder import verdict_to_stix
from ncs.taxii.server import _objects as taxii_objects
from ncs.core.logging import get_logger

log = get_logger("orchestrator.v4")


class OrchestratorV4(OrchestratorV3):
    def __init__(self, vault, twin, siem=None, soar=None, audit=None,
                 sealed_audit: SealedAuditLog | None = None):
        super().__init__(vault, twin, siem=siem, soar=soar, audit=audit)
        self.sealed_audit = sealed_audit or SealedAuditLog(
            "./data/audit_v4.log", anchor=FileAnchor("./data/anchors_v4.jsonl"))
        self.executor = AnchoredExecutor(self.gate, self.sealed_audit)

    async def process(self, event):
        result = await super().process(event)   # V3 pipeline
        if "verdict" in result:
            bundle = verdict_to_stix(
                ThreatVerdict(**result["verdict"]),
                [],   # signals carried through V3 result if extended
            )
            taxii_objects.append(bundle)
            self.sealed_audit.append("stix_published", {"bundle_id": bundle["id"]})
            log.info("stix_published", bundle_id=bundle["id"])
        return result
