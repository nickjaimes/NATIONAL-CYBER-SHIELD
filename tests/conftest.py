import pytest, tempfile, os
from ncs.recovery.vault import ImmutableVault
from ncs.recovery.digital_twin import DigitalTwin
from ncs.recovery.orchestrator import Orchestrator

@pytest.fixture
def vault(tmp_path):
    return ImmutableVault(str(tmp_path / "vault"))

@pytest.fixture
def orchestrator(vault):
    return Orchestrator(vault, DigitalTwin())
