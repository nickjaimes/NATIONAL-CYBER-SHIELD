"""Staged key rotation with old-key grace window."""
import os, secrets, time
from cryptography.fernet import Fernet


class KeyManager:
    def __init__(self, path: str, grace_s: int = 86400):
        self.path = path
        self.grace_s = grace_s
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            self._write(secrets.token_bytes(32))

    def _write(self, data: bytes):
        with open(self.path, "wb") as f:
            f.write(data)

    def rotate(self) -> dict:
        old = self._read()
        new = secrets.token_bytes(32)
        # keep old in grace sidecar
        with open(self.path + ".prev", "wb") as f:
            f.write(old)
        self._write(new)
        return {"rotated_at": time.time(), "grace_until": time.time() + self.grace_s}

    def _read(self) -> bytes:
        with open(self.path, "rb") as f:
            return f.read()

    def current(self) -> bytes:
        return self._read()

    def in_grace(self) -> bool:
        p = self.path + ".prev"
        return os.path.exists(p) and (time.time() - os.path.getmtime(p)) < self.grace_s
