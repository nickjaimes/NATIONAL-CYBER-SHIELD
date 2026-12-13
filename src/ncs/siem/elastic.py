import httpx
from ncs.siem.base import SIEMSink, to_ecs
from ncs.core.events import ThreatVerdict, RiskSignal


class ElasticSink(SIEMSink):
    name = "elastic"

    def __init__(self, url: str, api_key: str, index: str = "ncs-verdicts"):
        self.url, self.api_key, self.index = url.rstrip("/"), api_key, index

    async def emit(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> bool:
        doc = to_ecs(verdict, signals)
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(f"{self.url}/{self.index}/_doc",
                             headers={"Authorization": f"ApiKey {self.api_key}"},
                             json=doc)
            return r.status_code in (200, 201)
