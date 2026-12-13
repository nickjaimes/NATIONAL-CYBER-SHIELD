"""Deterministic attack scenarios for pipeline validation."""
from __future__ import annotations
from dataclasses import dataclass
from ncs.core.events import RawEvent, Modality


@dataclass
class Scenario:
    name: str
    events: list[RawEvent]
    expected_severity: str          # "critical" | "high" | "medium" | "low" | "info"
    notes: str = ""


def _ev(modality: Modality, payload: dict, source="redteam") -> RawEvent:
    return RawEvent(source=source, modality=modality, payload=payload)


def lateral_movement() -> Scenario:
    evs = []
    for i in range(8):
        evs.append(_ev(Modality.NETWORK, {
            "src": f"10.0.1.{10 + i}", "dst": "10.0.2.15",
            "port": 445, "bytes": 4_000_000, "proto": "tcp", "flags": "S",
        }))
    return Scenario(
        name="lateral_movement",
        events=evs,
        expected_severity="high",
        notes="SMB fan-in to single host — classic lateral movement.",
    )


def c2_beacon() -> Scenario:
    evs = []
    for _ in range(6):
        evs.append(_ev(Modality.NETWORK, {
            "src": "10.0.3.7", "dst": "10.0.2.15",
            "port": 443, "bytes": 512, "proto": "tcp", "flags": "S",
        }))
    evs.append(_ev(Modality.THREAT_INTEL, {"ioc": "10.0.2.15", "feed": "cisa"}))
    return Scenario(
        name="c2_beacon",
        events=evs,
        expected_severity="critical",
        notes="Periodic small beacon to known IOC.",
    )


def credential_stuffing() -> Scenario:
    evs = []
    for user in ["admin", "root", "alice", "bob"]:
        evs.append(_ev(Modality.IDENTITY, {
            "host": "ws-01", "user": user, "process": "powershell",
            "posture_score": 0.3,
        }))
    return Scenario(
        name="credential_stuffing",
        events=evs,
        expected_severity="high",
        notes="Risky users + powershell + bad posture.",
    )


def benign_backup() -> Scenario:
    evs = [_ev(Modality.NETWORK, {
        "src": "10.0.1.10", "dst": "10.0.2.20",
        "port": 22, "bytes": 200_000, "proto": "tcp", "flags": "A",
    }) for _ in range(3)]
    return Scenario(
        name="benign_backup",
        events=evs,
        expected_severity="info",
        notes="Normal SSH traffic — should NOT trigger action.",
    )


ALL = [lateral_movement, c2_beacon, credential_stuffing, benign_backup]
