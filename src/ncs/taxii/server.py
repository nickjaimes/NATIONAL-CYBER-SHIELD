"""Minimal TAXII 2.1 server (discovery + API root + collection) via FastAPI."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid, datetime

app = FastAPI(title="NCS TAXII 2.1")

API_ROOT = "ncs-api-root"
COLLECTION_ID = "ncs-verdicts"
_objects: list[dict] = []


def _now(): return datetime.datetime.utcnow().isoformat() + "Z"


@app.get("/taxii2/")
async def discovery():
    return {
        "title": "NCS TAXII 2.1",
        "description": "National Cyber Shield threat intelligence",
        "default": f"/taxii2/{API_ROOT}/",
        "api_roots": [f"/taxii2/{API_ROOT}/"],
    }


@app.get("/taxii2/{root}/")
async def api_root(root: str):
    if root != API_ROOT:
        raise HTTPException(404)
    return {
        "title": "NCS API Root",
        "versions": ["application/taxii+json;version=2.1"],
        "max_content_length": 10485760,
    }


@app.get("/taxii2/{root}/collections/")
async def collections(root: str):
    return {"collections": [{
        "id": COLLECTION_ID, "title": "NCS Verdicts",
        "description": "STIX indicators from NCS shield",
        "can_read": True, "can_write": True,
        "media_types": ["application/stix+json;version=2.1"],
    }]}


class StixObjectIn(BaseModel):
    stix: dict


@app.post("/taxii2/{root}/collections/{cid}/objects/")
async def add_objects(root: str, cid: str, body: StixObjectIn):
    if cid != COLLECTION_ID:
        raise HTTPException(404)
    _objects.append(body.stix)
    return {"status": "success", "id": body.stix.get("id", str(uuid.uuid4()))}


@app.get("/taxii2/{root}/collections/{cid}/objects/")
async def get_objects(root: str, cid: str):
    return {"objects": _objects, "more": False}
