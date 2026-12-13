"""RFC 6962-style Merkle batch root over audit entry hashes."""
from __future__ import annotations
import hashlib


def _hash_leaf(data: bytes) -> bytes:
    return hashlib.sha256(b"\x00" + data).digest()


def _hash_node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def merkle_root(entry_hashes: list[str]) -> str:
    """Compute the RFC 6962 Merkle Tree Hash over hex-encoded leaf hashes."""
    if not entry_hashes:
        return hashlib.sha256(b"").hexdigest()
    leaves = [bytes.fromhex(h) for h in entry_hashes]
    while len(leaves) > 1:
        if len(leaves) % 2 == 1:
            leaves.append(leaves[-1])          # promote unpaired
        leaves = [_hash_node(leaves[i], leaves[i + 1]) for i in range(0, len(leaves), 2)]
    return leaves[0].hex()
