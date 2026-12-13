import numpy as np
from ncs.federation.poisoning import ICSScorer

def test_ics_downweights_outlier():
    scorer = ICSScorer(n_classes=3)
    honest = [np.array([0.8, 0.1, 0.1]), np.array([0.1, 0.8, 0.1])]
    crowd  = [np.array([0.8, 0.1, 0.1]), np.array([0.1, 0.8, 0.1])]
    adv    = [np.array([0.8, 0.1, 0.1]), np.array([0.1, 0.8, 0.1])]
    bad = [np.array([0.1, 0.8, 0.1]), np.array([0.1, 0.1, 0.8])]
    s_honest = scorer.score_client(honest, crowd, adv)
    s_bad = scorer.score_client(bad, crowd, adv)
    assert s_honest.mean() > s_bad.mean()
