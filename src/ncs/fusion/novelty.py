"""Calibrated novelty: distance from running feature distribution."""
import numpy as np
from collections import deque

class NoveltyCalibrator:
    def __init__(self, dim: int = 5, window: int = 500, threshold: float = 0.55):
        self.dim, self.window, self.threshold = dim, window, threshold
        self.buf: deque[np.ndarray] = deque(maxlen=window)
        self.mean = np.zeros(dim)
        self.cov_inv = np.eye(dim)

    def _featurize(self, fused_score: float, attribution: dict[str, float], n_signals: int):
        vals = list(attribution.values())[: self.dim]
        vals += [0.0] * (self.dim - len(vals))
        v = np.array([fused_score, n_signals / 5.0] + vals[: self.dim - 2])
        return v

    def update(self, v: np.ndarray):
        self.buf.append(v)
        if len(self.buf) > 20:
            arr = np.stack(self.buf)
            self.mean = arr.mean(axis=0)
            cov = np.cov(arr.T) + 1e-3 * np.eye(self.dim)
            self.cov_inv = np.linalg.pinv(cov)

    def novelty(self, v: np.ndarray) -> float:
        d = v - self.mean
        maha = float(np.sqrt(d @ self.cov_inv @ d))
        return float(np.clip(maha / 4.0, 0.0, 1.0))
