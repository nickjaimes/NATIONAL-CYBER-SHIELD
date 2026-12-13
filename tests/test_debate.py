import pytest
from ncs.debate.rollmas import DebatePosition, negotiate

def test_negotiate_returns_consensus():
    positions = [
        DebatePosition("a", "attack", 0.9, "clear C2", "isolate", [0.1, 1.0, 0.9]),
        DebatePosition("b", "attack", 0.8, "IOC match", "isolate", [0.2, 1.0, 0.8]),
        DebatePosition("c", "uncertain", 0.5, "low novelty", "monitor", [0.3, 0.5, 0.5]),
    ]
    winner = negotiate(positions, rounds=3)
    assert winner.verdict in ("attack", "uncertain")
    assert 0.0 <= winner.confidence <= 1.0
