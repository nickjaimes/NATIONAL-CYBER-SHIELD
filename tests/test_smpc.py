import numpy as np
from ncs.federation.smpc import split, reconstruct, SecureAggregator, encode_vector

def test_shamir_roundtrip():
    shares = split(42, n=5, t=3)
    assert reconstruct(shares[:3]) == 42

def test_secure_aggregator_sums():
    agg = SecureAggregator(n_clients=3, epsilon=1e9)  # no noise for determinism
    agg.submit_shares("a", encode_vector([100, 200]))
    agg.submit_shares("b", encode_vector([300, 400]))
    agg.submit_shares("c", encode_vector([500, 600]))
    result = agg.aggregate()
    assert abs(result[0] - 900) < 1.0
    assert abs(result[1] - 1200) < 1.0
