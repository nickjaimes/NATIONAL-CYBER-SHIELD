import httpx, base64
from ncs.soar.base import SOARSink, soar_payload
from ncs.core.events import ThreatVerdict, RiskSignal


class ServiceNowSink(SOARSink):
    name = "servicenow"

    def __init__(self, instance_url: str, user: str, password: str):
        self.url = instance_url.rstrip("/")
        creds = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.headers = {"Authorization": f"Basic {creds}",
                        "Content-Type": "application/json", "Accept": "application/json"}

    async def push_incident(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
        p = soar_payload(verdict, signals)
        body = {
            "short_description": f"NCS {verdict.severity.value}: {p['incident_id']}",
            "description": p["explanation"],
            "urgency": {"info": "3", "low": "3", "medium": "2",
                        "high": "1", "critical": "1"}[verdict.severity.value],
            "category": "security",
            "cmdb_ci": "ncs-shield",
        }
        async with httpx.AsyncClient(timeout=15) as c:
            r = await c.post(f"{self.url}/api/now/table/incident",
                             headers=self.headers, json=body)
            return {"status": r.status_code,
                    "sys_id": r.json()["result"]["sys_id"] if r.status_code == 201 else None}
