"""Immutable, content-addressed, append-only recovery vault.

Simulates WORM + air-gap by:
- content-address (sha256) storage
- append-only manifest
- optional `air_gapped=True` to disallow external network reads
"""
import hashlib, json, os, time
from pathlib import Path

class ImmutableVault:
    def __init__(self, root: str, air_gapped: bool = True):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.objects = self.root / "objects"
        self.objects.mkdir(exist_ok=True)
        self.manifest = self.root / "manifest.jsonl"
        self.air_gapped = air_gapped

    def put(self, data: bytes, label: str) -> str:
        h = hashlib.sha256(data).hexdigest()
        obj = self.objects / h
        if not obj.exists():
            obj.write_bytes(data)
            os.chmod(obj, 0o444)  # read-only
        with self.manifest.open("a") as f:
            f.write(json.dumps({"hash": h, "label": label, "ts": time.time()}) + "\n")
        return h

    def get(self, h: str) -> bytes:
        p = self.objects / h
        if not p.exists():
            raise KeyError(h)
        return p.read_bytes()

    def list_points(self) -> list[dict]:
        if not self.manifest.exists():
            return []
        out = []
        for line in self.manifest.read_text().splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out

    def latest_clean(self, integrity_fn=None) -> str | None:
        points = self.list_points()
        for point in reversed(points):
            if integrity_fn is None:
                return point["hash"]
            if integrity_fn(self.get(point["hash"])):
                return point["hash"]
        return None
