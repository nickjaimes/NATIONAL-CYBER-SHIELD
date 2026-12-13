"""Log anomaly scoring via TF-IDF + isolation forest (online-ish)."""
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.ensemble import IsolationForest
import numpy as np
from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

class LogTextProcessor(ModalityProcessor):
    name = "log_text"
    def __init__(self):
        self.vec = HashingVectorizer(n_features=256, alternate_sign=False, norm="l2")
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self._bootstrapped = False
        self._buf: list[np.ndarray] = []

    def _to_text(self, event: RawEvent) -> str:
        return " ".join(f"{k}={v}" for k, v in event.payload.items())

    def score(self, event: RawEvent) -> RiskSignal:
        x = self.vec.transform([self._to_text(event)]).toarray()
        self._buf.append(x)
        if len(self._buf) > 200:
            self._buf.pop(0)
        if len(self._buf) >= 50:
            if not self._bootstrapped:
                self.model.fit(np.vstack(self._buf))
                self._bootstrapped = True
            raw = -self.model.score_samples(x)[0]  # higher = more anomalous
            risk = float(np.clip((raw + 0.5) / 1.5, 0.0, 1.0))
        else:
            risk = 0.0
        return RiskSignal(event_id=event.id, modality=Modality.LOG,
                          score=risk, confidence=0.7 if self._bootstrapped else 0.2,
                          reason=f"iforest_risk={risk:.3f}")
