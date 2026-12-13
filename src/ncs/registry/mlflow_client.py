"""Alias-based model resolution. Falls back to local default if MLflow absent."""
from __future__ import annotations
import os
from pathlib import Path

try:
    import mlflow
    from mlflow.tracking import MlflowClient
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False


class ModelRegistry:
    def __init__(self, tracking_uri: str | None = None):
        self.tracking_uri = tracking_uri or os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
        if HAS_MLFLOW:
            mlflow.set_tracking_uri(self.tracking_uri)
            self.client = MlflowClient()
        else:
            self.client = None

    def resolve(self, model_name: str, alias: str = "champion") -> str:
        """Return local artifact path for `model_name@alias`."""
        if not self.client:
            return f"./models/{model_name}.default"
        try:
            version = self.client.get_model_version_by_alias(model_name, alias)
            local = mlflow.artifacts.download_artifacts(
                f"runs:/{version.run_id}/model", dst_path=f"./models/{model_name}-{alias}"
            )
            return local
        except Exception:
            return f"./models/{model_name}.default"

    def promote(self, model_name: str, version: str, alias: str = "champion",
                min_accuracy: float = 0.92) -> dict:
        if not self.client:
            return {"status": "mlflow_unavailable"}
        mv = self.client.get_model_version(model_name, version)
        metrics = self.client.get_run(mv.run_id).data.metrics
        if metrics.get("accuracy", 0.0) < min_accuracy:
            return {"status": "rejected", "reason": f"accuracy {metrics.get('accuracy')} < {min_accuracy}"}
        self.client.set_registered_model_alias(model_name, alias, version)
        return {"status": "promoted", "alias": alias, "version": version}
