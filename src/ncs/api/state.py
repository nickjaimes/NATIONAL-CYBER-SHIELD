from functools import lru_cache
from ncs.core.config import get_settings
from ncs.recovery.vault import ImmutableVault
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.orchestrator import Orchestrator

@lru_cache
def get_vault():
    return ImmutableVault(get_settings().vault_path)

@lru_cache
def get_twin():
    return DigitalTwin()

@lru_cache
def get_orchestrator():
    return Orchestrator(get_vault(), get_twin())
