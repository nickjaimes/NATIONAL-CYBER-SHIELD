from ncs.modalities.network_gat import NetworkGATProcessor
from ncs.core.events import RawEvent, Modality

def test_gat_returns_signal():
    p = NetworkGATProcessor()
    for i in range(10):
        ev = RawEvent(source="t", modality=Modality.NETWORK,
                      payload={"src": f"10.0.0.{i}", "dst": "10.0.0.99",
                               "port": 443, "bytes": 5000, "proto": "tcp"})
        s = p.score(ev)
    assert 0.0 <= s.score <= 1.0
