"""Evaluation-gated promotion pipeline."""
from __future__ import annotations
from ncs.registry.mlflow_client import ModelRegistry


class Promoter:
    GATES = {
        "payload_vit": {"min_accuracy": 0.93, "min_f1": 0.90},
        "network_gat":  {"min_accuracy": 0.88, "min_f1": 0.85},
    }

    def __init__(self, registry: ModelRegistry | None = None):
        self.registry = registry or ModelRegistry()

    def promote(self, model_name: str, version: str, alias: str = "champion") -> dict:
        gate = self.GATES.get(model_name, {"min_accuracy": 0.85})
        return self.registry.promote(model_name, version, alias,
                                     min_accuracy=gate["min_accuracy"])
