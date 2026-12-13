import httpx
from ncs.soar.base import SOARSink, sign, soar_payload
from ncs.core.events import ThreatVerdict, RiskSignal


class TinesSink(SOARSink):
    name = "tines"

    def __init__(self, webhook_url: str, signing_secret: str):
        self.webhook_url, self.secret = webhook_url, signing_secret

    async def push_incident(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> dict:
        body = soar_payload(verdict, signals)
        raw = __import__("json").dumps(body).encode()
        headers = {"Content-Type": "application/json", "X-Signature": sign(raw, self.secret)}
        async with httpx.AsyncClient(timeout=15) as c:
            r = await c.post(self.webhook_url, content=raw, headers=headers)
            return {"status": r.status_code, "run_id": r.headers.get("X-Run-Id")}
