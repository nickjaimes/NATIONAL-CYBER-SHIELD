"""Per-class Independent Class-wise Coherence Score (ICS) for FL poisoning detection."""
from __future__ import annotations
import numpy as np


class ICSScorer:
    """Scores each client per class; down-weights poisoned classes before aggregation."""

    def __init__(self, n_classes: int, weights: dict | None = None):
        self.n_classes = n_classes
        self.weights = weights or {
            "consistency": 0.35, "confidence": 0.25,
            "inverse_entropy": 0.20, "adversarial_robust": 0.20,
        }

    def _entropy(self, probs: np.ndarray) -> float:
        p = np.clip(probs, 1e-9, 1.0)
        return float(-np.sum(p * np.log(p)))

    def score_client(self, client_probs: list[np.ndarray],
                     crowd_probs: list[np.ndarray],
                     adv_probs: list[np.ndarray]) -> np.ndarray:
        """Return per-class trust scores in [0, 1]."""
        scores = np.zeros(self.n_classes)
        for c in range(self.n_classes):
            cl = np.array([p[c] for p in client_probs])
            cr = np.array([p[c] for p in crowd_probs])
            ad = np.array([p[c] for p in adv_probs])

            # 1. output consistency: agreement with crowd on clean inputs
            consistency = 1.0 - np.mean(np.abs(cl - cr))
            # 2. class confidence: mean predicted prob for this class
            confidence = float(np.mean(cl))
            # 3. inverse entropy: decisive predictions
            inv_ent = 1.0 - np.mean([self._entropy(p) / np.log(self.n_classes)
                                     for p in client_probs])
            # 4. adversarial robustness: prediction stability under MI-FGSM
            robust = 1.0 - np.mean(np.abs(cl - ad))
            scores[c] = (
                self.weights["consistency"] * consistency +
                self.weights["confidence"] * confidence +
                self.weights["inverse_entropy"] * inv_ent +
                self.weights["adversarial_robust"] * robust
            )
        return scores

    def trust_weights(self, all_client_scores: list[np.ndarray]) -> np.ndarray:
        """Aggregate per-class scores across clients into per-client aggregation weights."""
        stacked = np.stack(all_client_scores)          # (n_clients, n_classes)
        return stacked.mean(axis=1)                    # per-client trust
