"""NIST SP 800-61r3 phase mapping for NCS events/actions."""
PHASES = {
    "PREPARATION": {
        "controls": ["policy-gate", "immutable-vault", "key-rotation"],
        "ncs_components": ["policy.gate.PolicyGate", "recovery.vault.ImmutableVault"],
    },
    "DETECTION_AND_ANALYSIS": {
        "controls": ["multi-modal-fusion", "novelty-calibration", "llm-triage"],
        "ncs_components": ["fusion.attention_fusion", "agents.llm_investigator"],
    },
    "CONTAINMENT_ERADICATION_RECOVERY": {
        "controls": ["digital-twin-sim", "verified-pit-restore", "air-gap"],
        "ncs_components": ["recovery.digital_twin", "recovery.vault"],
    },
    "POST_INCIDENT_ACTIVITY": {
        "controls": ["audit-log", "redteam-regression", "lessons-learned"],
        "ncs_components": ["compliance.audit", "redteam.harness"],
    },
}


def map_action(action_name: str) -> str:
    """Map an NCS action to its NIST phase."""
    return {
        "isolate_affected_hosts": "CONTAINMENT_ERADICATION_RECOVERY",
        "restore_from_verified_pit": "CONTAINMENT_ERADICATION_RECOVERY",
        "monitor": "DETECTION_AND_ANALYSIS",
    }.get(action_name, "DETECTION_AND_ANALYSIS")
