"""Convert NCS ThreatVerdicts into STIX 2.1 objects."""
from __future__ import annotations
import uuid, datetime
try:
    import stix2
    HAS_STIX = True
except ImportError:
    HAS_STIX = False

from ncs.core.events import ThreatVerdict, RiskSignal


def verdict_to_stix(verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    indicator = {
        "type": "indicator",
        "spec_version": "2.1",
        "id": f"indicator--{uuid.uuid4()}",
        "created": now, "modified": now,
        "name": f"NCS verdict {verdict.verdict_id}",
        "description": verdict.explanation,
        "pattern": f"[x-ncs:verdict = '{verdict.severity.value}']",
        "pattern_type": "stix",
        "valid_from": now,
        "labels": ["malicious-activity"] if verdict.score > 0.6 else ["benign"],
        "confidence": int(verdict.score * 100),
        "extensions": {
            "x-ncs": {
                "verdict_id": verdict.verdict_id,
                "novelty": verdict.novelty,
                "modality_attribution": verdict.modality_attribution,
            }
        },
    }
    attack_patterns = []
    if verdict.score > 0.6:
        attack_patterns.append({
            "type": "attack-pattern",
            "spec_version": "2.1",
            "id": f"attack-pattern--{uuid.uuid4()}",
            "created": now, "modified": now,
            "name": "T1071 Application Layer Protocol",
            "external_references": [{"source_name": "mitre-attack",
                                     "external_id": "T1071"}],
        })
    bundle = {"type": "bundle", "id": f"bundle--{uuid.uuid4()}",
              "objects": [indicator] + attack_patterns}
    return bundle
