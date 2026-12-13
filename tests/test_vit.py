from ncs.modalities.payload_vit import PayloadViTProcessor, bytes_to_image
from ncs.core.events import RawEvent, Modality

def test_vit_scores_returns_range():
    p = PayloadViTProcessor()
    ev = RawEvent(source="t", modality=Modality.PAYLOAD,
                  payload={"bytes_blob": b"\xde\xad\xbe\xef" * 256})
    s = p.score(ev)
    assert 0.0 <= s.score <= 1.0
    assert s.confidence >= 0.5

def test_bytes_to_image_shape():
    img = bytes_to_image(b"\x00" * 1024, size=32)
    assert img.shape == (32, 32)
    assert img.max() <= 1.0
