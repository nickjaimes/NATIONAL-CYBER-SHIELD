import httpx
from ncs.soar.base import SOARSink, soar_payload
from ncs.core.events import ThreatVerdict, RiskSignal


class XSOARSink(SOARSink):
    name = "xsoar"

    def __init__(self, base_url: str, api_key: str, playbook_id: str):
        self.base_url, self.api_key, self.playbook = base_url.rstrip("/"), api_key, playbook_id

    async def push_incident(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
        incident = soar_payload(verdict, signals)
        body = {
            "name": f"NCS {verdict.severity.value.upper()} — {incident['incident_id']}",
            "type": "NCS Shield",
            "severity": {"info": 1, "low": 1, "medium": 2, "high": 3, "critical": 4}[verdict.severity.value],
            "details": __import__("json").dumps(incident),
            "playbookId": self.playbook,
        }
        async with httpx.AsyncClient(timeout=15) as c:
            r = await c.post(f"{self.base_url}/incident",
                             headers={"Authorization": self.api_key},
                             json=body)
            return {"status": r.status_code, "incident_id": r.json().get("id") if r.status_code == 200 else None}
