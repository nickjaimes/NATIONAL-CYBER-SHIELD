from fastapi import APIRouter
from pydantic import BaseModel
from ncs.core.events import RawEvent, Modality
from ncs.api.state import get_orchestrator, get_vault
from ncs.compliance.keys import KeyManager

router = APIRouter()
_km = KeyManager("./data/keys/master.key")

class EventIn(BaseModel):
    source: str
    modality: str
    payload: dict

@router.get("/health")
async def health(): return {"status": "ok", "version": "2.0"}

@router.post("/events")
async def ingest(ev: EventIn):
    raw = RawEvent(source=ev.source, modality=Modality(ev.modality), payload=ev.payload)
    return await get_orchestrator().process(raw)

@router.get("/verdicts")
async def verdicts(limit: int = 50):
    return [v.model_dump() for v in get_orchestrator().verdicts[-limit:]]

@router.get("/vault/points")
async def vault_points(): return get_vault().list_points()

@router.post("/vault/snapshot")
async def vault_snapshot(label: str = "manual"):
    return {"hash": get_vault().put(b"state-" + label.encode(), label=label)}

@router.post("/admin/keys/rotate")
async def rotate_keys(): return _km.rotate()

@router.get("/admin/keys/status")
async def key_status(): return {"in_grace": _km.in_grace()}

@router.get("/admin/audit/verify")
async def audit_verify():
    return {"valid": get_orchestrator().audit.verify()}
