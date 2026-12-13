"""Poll an external TAXII 2.1 feed for new indicators."""
import httpx


class TAXIIClient:
    def __init__(self, base_url: str, collection_id: str,
                 user: str = "", password: str = ""):
        self.base_url = base_url.rstrip("/")
        self.collection_id = collection_id
        self.auth = (user, password) if user else None

    async def fetch(self, added_after: str | None = None) -> list[dict]:
        params = {"added_after": added_after} if added_after else {}
        url = f"{self.base_url}/collections/{self.collection_id}/objects/"
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.get(url, params=params, auth=self.auth,
                            headers={"Accept": "application/taxii+json;version=2.1"})
            r.raise_for_status()
            return r.json().get("objects", [])
