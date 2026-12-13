from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field
import uuid

class Modality(str, Enum):
    NETWORK = "network"
    PAYLOAD = "payload"
    LOG = "log"
    IDENTITY = "identity"
    THREAT_INTEL = "threat_intel"

class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RawEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: str
    modality: Modality
    ts: datetime = Field(default_factory=datetime.utcnow)
    payload: dict[str, Any]

class RiskSignal(BaseModel):
    event_id: str
    modality: Modality
    score: float
    confidence: float
    reason: str = ""

class ThreatVerdict(BaseModel):
    verdict_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_ids: list[str]
    severity: Severity
    score: float
    novelty: float
    explanation: str
    modality_attribution: dict[str, float] = {}
    recommended_action: Optional[str] = None
