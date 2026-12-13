import tempfile
from ncs.anchoring.sealed_audit import SealedAuditLog
from ncs.anchoring.anchor import FileAnchor

def test_sealed_audit_roundtrip(tmp_path):
    anchor_path = str(tmp_path / "anchors.jsonl")
    log = SealedAuditLog(str(tmp_path / "audit.log"),
                         anchor=FileAnchor(anchor_path),
                         checkpoint_every=3)
    for i in range(5):
        log.append("test", {"i": i})
    log.seal_now()
    result = log.verify()
    assert result["valid"] is True

def test_sealed_audit_detects_tamper(tmp_path):
    p = tmp_path / "audit.log"
    log = SealedAuditLog(str(p), anchor=FileAnchor(str(tmp_path / "a.jsonl")), checkpoint_every=10)
    log.append("test", {"i": 1})
    log.append("test", {"i": 2})
    # tamper
    lines = p.read_text().splitlines()
    lines[0] = lines[0].replace('"i": 1', '"i": 99')
    p.write_text("\n".join(lines) + "\n")
    assert log.verify()["valid"] is False
