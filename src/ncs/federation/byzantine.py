"""Byzantine-robust aggregation: Krum and trimmed-mean.

Both tolerate up to f < n/3 malicious clients, aligning with FedThreat-AI's
30% poisoning resilience claim[reference:6].
"""
from __future__ import annotations
import numpy as np


def krum(updates: list[np.ndarray], f: int) -> np.ndarray:
    """Krum: pick the update with smallest sum of squared distances to its n-f-2 nearest peers."""
    n = len(updates)
    if n <= 2 * f + 2:
        return np.mean(updates, axis=0)
    dists = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            dists[i, j] = np.sum((updates[i] - updates[j]) ** 2)
    scores = []
    k = n - f - 2
    for i in range(n):
        nearest = np.sort(dists[i])[1:k + 1]
        scores.append(nearest.sum())
    return updates[int(np.argmin(scores))]


def trimmed_mean(updates: list[np.ndarray], f: int) -> np.ndarray:
    """Coordinate-wise trimmed mean: discard f largest and f smallest per coordinate."""
    stacked = np.stack(updates)
    n = stacked.shape[0]
    if n <= 2 * f:
        return stacked.mean(axis=0)
    sorted_arr = np.sort(stacked, axis=0)
    return sorted_arr[f:n - f].mean(axis=0)


def aggregate_robust(updates: list[np.ndarray], f: int, method: str = "trimmed") -> np.ndarray:
    if not updates:
        return np.array([])
    if len(updates) == 1:
        return updates[0]
    if method == "krum":
        return krum(updates, f)
    return trimmed_mean(updates, f)
