"""Sealed audit: hash chain + periodic Merkle checkpoint + external anchor."""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
from ncs.anchoring.merkle import merkle_root
from ncs.anchoring.anchor import ExternalAnchor, FileAnchor


class SealedAuditLog:
    def __init__(self, path: str, anchor: ExternalAnchor | None = None,
                 checkpoint_every: int = 100):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.anchor = anchor or FileAnchor()
        self.checkpoint_every = checkpoint_every
        self._prev_hash = "0" * 64
        self._entry_count = 0
        self._entry_hashes: list[str] = []
        self._last_checkpoint: dict | None = None

    def append(self, event_type: str, payload: dict) -> dict:
        record = {
            "seq": self._entry_count + 1,
            "ts": time.time(),
            "event_type": event_type,
            "payload": payload,
            "prev_hash": self._prev_hash,
        }
        raw = json.dumps(record, sort_keys=True).encode()
        record["hash"] = hashlib.sha256(raw).hexdigest()
        with self.path.open("a") as f:
            f.write(json.dumps(record) + "\n")
        self._prev_hash = record["hash"]
        self._entry_count += 1
        self._entry_hashes.append(record["hash"])

        if self._entry_count % self.checkpoint_every == 0:
            self._seal()
        return record

    def _seal(self) -> dict:
        root = merkle_root(self._entry_hashes)
        checkpoint = {"seq": self._entry_count, "root": root, "ts": time.time()}
        proof = self.anchor.anchor(checkpoint)
        self._last_checkpoint = {"checkpoint": checkpoint, "proof": proof}
        return self._last_checkpoint

    def seal_now(self) -> dict:
        return self._seal()

    def verify(self) -> dict:
        """Walk chain + verify last external anchor."""
        entries = []
        for line in self.path.read_text().splitlines():
            if line.strip():
                entries.append(json.loads(line))
        prev = "0" * 64
        for e in entries:
            if e["prev_hash"] != prev:
                return {"valid": False, "reason": f"chain break at seq {e['seq']}"}
            recomputed = hashlib.sha256(
                json.dumps({k: v for k, v in e.items() if k != "hash"}, sort_keys=True).encode()
            ).hexdigest()
            if recomputed != e["hash"]:
                return {"valid": False, "reason": f"hash mismatch at seq {e['seq']}"}
            prev = e["hash"]

        # verify last checkpoint against anchor
        if self._last_checkpoint:
            cp = self._last_checkpoint["checkpoint"]
            proof = self._last_checkpoint["proof"]
            recomputed_root = merkle_root([e["hash"] for e in entries[: cp["seq"]]])
            if recomputed_root != cp["root"]:
                return {"valid": False, "reason": "checkpoint root mismatch"}
            if not self.anchor.verify(cp, proof):
                return {"valid": False, "reason": "external anchor proof invalid"}
        return {"valid": True, "entries": len(entries), "checkpoint": self._last_checkpoint}
