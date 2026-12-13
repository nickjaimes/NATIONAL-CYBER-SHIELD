import numpy as np
from ncs.federation.byzantine import trimmed_mean, krum

def test_trimmed_mean_rejects_outliers():
    good = [np.array([1.0, 1.0]) for _ in range(5)]
    bad = [np.array([100.0, 100.0]) for _ in range(2)]
    out = trimmed_mean(good + bad, f=2)
    assert out[0] < 2.0

def test_krum_rejects_outliers():
    good = [np.array([1.0, 1.0]) for _ in range(5)]
    bad = [np.array([100.0, 100.0]) for _ in range(2)]
    out = krum(good + bad, f=2)
    assert out[0] < 2.0
