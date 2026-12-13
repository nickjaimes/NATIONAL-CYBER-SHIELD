import httpx
from ncs.siem.base import SIEMSink, to_ecs
from ncs.core.events import ThreatVerdict, RiskSignal


class SplunkHECSink(SIEMSink):
    name = "splunk-hec"

    def __init__(self, url: str, token: str, index: str = "ncs", verify_tls: bool = True):
        self.url, self.token, self.index = url.rstrip("/"), token, index
        self.verify = verify_tls

    async def emit(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> bool:
        payload = {
            "time": __import__("time").time(),
            "host": "ncs",
            "source": "ncs:shield",
            "sourcetype": "_json",
            "index": self.index,
            "event": to_ecs(verdict, signals),
        }
        async with httpx.AsyncClient(verify=self.verify, timeout=10) as c:
            r = await c.post(f"{self.url}/services/collector/event",
                             headers={"Authorization": f"Splunk {self.token}"},
                             json=payload)
            return r.status_code == 200
