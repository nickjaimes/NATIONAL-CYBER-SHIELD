import base64, hashlib, hmac, json, time
import httpx
from ncs.siem.base import SIEMSink, to_ecs
from ncs.core.events import ThreatVerdict, RiskSignal


class SentinelSink(SIEMSink):
    name = "sentinel"

    def __init__(self, workspace_id: str, shared_key_b64: str, log_type: str = "NCS_Verdicts"):
        self.workspace_id = workspace_id
        self.key = base64.b64decode(shared_key_b64)
        self.log_type = log_type

    def _sign(self, body: bytes, date: str, length: int) -> str:
        string_to_hash = f"POST\n{length}\napplication/json\nx-ms-date:{date}\n/api/logs"
        sig = hmac.new(self.key, string_to_hash.encode(), hashlib.sha256).digest()
        return base64.b64encode(sig).decode()

    async def emit(self, verdict: ThreatVerdict, signals: list[RiskSignal]) -> bool:
        doc = [to_ecs(verdict, signals)]
        body = json.dumps(doc).encode()
        date = time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime())
        sig = self._sign(body, date, len(body))
        auth = (f"SharedKey {self.workspace_id}:{sig}")
        headers = {
            "Content-Type": "application/json",
            "Authorization": auth,
            "Log-Type": self.log_type,
            "x-ms-date": date,
        }
        url = f"https://{self.workspace_id}.ods.opinsights.azure.com/api/logs?api-version=2016-04-01"
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(url, content=body, headers=headers)
            return r.status_code in (200, 202)
