from ncs.anchoring.sealed_audit import SealedAuditLog
from ncs.anchoring.anchor import FileAnchor

log = SealedAuditLog("./data/audit_v4.log",
                     anchor=FileAnchor("./data/anchors_v4.jsonl"),
                     checkpoint_every=5)
for i in range(12):
    log.append("demo", {"i": i})
log.seal_now()
print(log.verify())
