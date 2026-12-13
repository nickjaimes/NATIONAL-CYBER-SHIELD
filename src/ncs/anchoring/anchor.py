"""External anchor adapters: filesystem timestamp, OTS stub, RFC-3161 stub."""
from __future__ import annotations
import json, os, time
from abc import ABC, abstractmethod
from pathlib import Path


class ExternalAnchor(ABC):
    @abstractmethod
    def anchor(self, checkpoint: dict) -> dict: ...

    @abstractmethod
    def verify(self, checkpoint: dict, proof: dict) -> bool: ...


class FileAnchor(ExternalAnchor):
    """Writes checkpoint to an append-only file in a separate directory (simulated external domain)."""
    name = "file"

    def __init__(self, path: str = "./data/anchors/checkpoints.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def anchor(self, checkpoint: dict) -> dict:
        proof = {"kind": "file", "ts": time.time(), "checkpoint": checkpoint}
        with self.path.open("a") as f:
            f.write(json.dumps(proof) + "\n")
        return proof

    def verify(self, checkpoint: dict, proof: dict) -> bool:
        return proof.get("checkpoint", {}).get("root") == checkpoint.get("root")


class OTSAnchor(ExternalAnchor):
    """Stub for OpenTimestamps — replace `anchor` with real `ots stamp` call."""
    name = "ots"

    def anchor(self, checkpoint: dict) -> dict:
        # in prod: run `ots stamp checkpoint.json`, read .ots proof
        return {"kind": "ots", "stub": True, "root": checkpoint["root"], "ts": time.time()}

    def verify(self, checkpoint: dict, proof: dict) -> bool:
        return proof.get("root") == checkpoint.get("root")


class BlockchainAnchor(ExternalAnchor):
    """Stub for EVM/Ethereum txid anchoring — replace with web3 call."""
    name = "blockchain"

    def anchor(self, checkpoint: dict) -> dict:
        # in prod: contract.store(root) -> tx_hash
        return {"kind": "evm", "stub": True, "root": checkpoint["root"],
                "tx_hash": "0x" + "ab" * 32, "ts": time.time()}

    def verify(self, checkpoint: dict, proof: dict) -> bool:
        return proof.get("root") == checkpoint.get("root")
