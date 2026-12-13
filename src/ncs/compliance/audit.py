"""Append-only JSON audit log with hash chaining."""
import hashlib, json, time
from pathlib import Path


class AuditLog:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._prev = self._tail_hash()

    def _tail_hash(self) -> str:
        if not self.path.exists():
            return "0" * 64
        with self.path.open("rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - 4096))
            lines = f.read().splitlines()
            return json.loads(lines[-1])["hash"] if lines else "0" * 64

    def append(self, event_type: str, payload: dict) -> str:
        record = {
            "ts": time.time(),
            "event_type": event_type,
            "payload": payload,
            "prev_hash": self._prev,
        }
        raw = json.dumps(record, sort_keys=True).encode()
        record["hash"] = hashlib.sha256(raw).hexdigest()
        with self.path.open("a") as f:
            f.write(json.dumps(record) + "\n")
        self._prev = record["hash"]
        return record["hash"]

    def verify(self) -> bool:
        prev = "0" * 64
        for line in self.path.read_text().splitlines():
            r = json.loads(line)
            if r["prev_hash"] != prev:
                return False
            recomputed = hashlib.sha256(
                json.dumps({k: v for k, v in r.items() if k != "hash"},
                           sort_keys=True).encode()
            ).hexdigest()
            if recomputed != r["hash"]:
                return False
            prev = r["hash"]
        return True
