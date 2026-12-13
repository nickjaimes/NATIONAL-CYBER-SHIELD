from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ncs.core.events import RawEvent, Modality
from ncs.api.state import get_orchestrator, get_vault

router = APIRouter()

class EventIn(BaseModel):
    source: str
    modality: str
    payload: dict

@router.get("/health")
async def health():
    return {"status": "ok"}

@router.post("/events")
async def ingest(ev: EventIn):
    orch = get_orchestrator()
    raw = RawEvent(source=ev.source, modality=Modality(ev.modality), payload=ev.payload)
    result = await orch.process(raw)
    return result

@router.get("/verdicts")
async def verdicts(limit: int = 50):
    orch = get_orchestrator()
    return [v.model_dump() for v in orch.verdicts[-limit:]]

@router.get("/vault/points")
async def vault_points():
    return get_vault().list_points()

@router.post("/vault/snapshot")
async def vault_snapshot(label: str = "manual"):
    v = get_vault()
    # snapshot current twin state as bytes (simulated)
    data = b"state-" + label.encode()
    h = v.put(data, label=label)
    return {"hash": h}
