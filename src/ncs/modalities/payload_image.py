"""Payload-as-image modality: renders bytes as grayscale image, extracts entropic features."""
import numpy as np, hashlib
from ncs.core.events import RawEvent, RiskSignal, Modality
from ncs.modalities.base import ModalityProcessor

class PayloadImageProcessor(ModalityProcessor):
    name = "payload_image"
    def __init__(self, size: int = 32):
        self.size = size

    def _to_image(self, data: bytes) -> np.ndarray:
        buf = np.frombuffer(data[:self.size*self.size].ljust(self.size*self.size, b"\x00"),
                            dtype=np.uint8)
        return buf.reshape(self.size, self.size)

    def score(self, event: RawEvent) -> RiskSignal:
        raw = event.payload.get("bytes_blob") or repr(event.payload).encode()
        img = self._to_image(raw)
        # entropy proxy: variance + mean absolute gradient (edges = packed code)
        var = float(img.var() / 255.0 ** 2)
        gy, gx = np.gradient(img.astype(float))
        edge = float(np.mean(np.abs(gx) + np.abs(gy)) / 255.0)
        risk = min(1.0, 0.6 * var + 0.8 * edge)
        return RiskSignal(event_id=event.id, modality=Modality.PAYLOAD,
                          score=risk, confidence=0.75,
                          reason=f"variance={var:.3f} edge={edge:.3f}")
