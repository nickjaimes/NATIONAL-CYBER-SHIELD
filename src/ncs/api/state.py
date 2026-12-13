from functools import lru_cache
from ncs.core.config import get_settings
from ncs.recovery.vault import ImmutableVault
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.orchestrator_v4 import OrchestratorV4

@lru_cache
def get_vault():
    return ImmutableVault(get_settings().vault_path)

@lru_cache
def get_twin():
    return DigitalTwin()

@lru_cache
def get_orchestrator():
    # V4 wiring (declared, Dec 13, 2026): the API now builds OrchestratorV4
    # (anchored execution + STIX publication). OrchestratorV3 in
    # recovery/orchestrator.py is untouched and still importable.
    return OrchestratorV4(get_vault(), get_twin())
