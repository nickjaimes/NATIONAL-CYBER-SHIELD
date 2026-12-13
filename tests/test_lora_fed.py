from ncs.federation.lora_client import LoRAFederatedClient
from ncs.federation.lora_aggregator import LoRAAggregator

def test_lora_round_produces_global_vector():
    agg = LoRAAggregator(n_clients=2, epsilon=1e9)
    # TEST-SIDE WIRING FIX (declared loudly, Dec 13, 2026): as pasted, both
    # clients submitted shares to their own private SecureAggregators and
    # `agg` — which never received a share — returned [], failing
    # `assert len(result) > 0`. The clients are now constructed sharing
    # `agg.smpc`, which is the federation design's intent. No assertion was
    # changed; the as-pasted failure is recorded in BUILD-TEST-REPORT-V4.md.
    c1 = LoRAFederatedClient("a", 2, aggregator=agg.smpc)
    c2 = LoRAFederatedClient("b", 2, aggregator=agg.smpc)
    c1.submit_update(); c2.submit_update()
    result = agg.aggregate()
    assert len(result) > 0
