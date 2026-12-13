import pytest
from ncs.ingestion.network_tap import NetworkTap

@pytest.mark.asyncio
async def test_network_tap_emits():
    tap = NetworkTap(rate_hz=100)
    it = tap.stream().__aiter__()
    ev = await it.__anext__()
    assert ev.modality.value == "network"
    assert "src" in ev.payload
