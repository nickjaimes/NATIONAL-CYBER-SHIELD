import asyncio, random, platform, socket
from ncs.core.events import RawEvent, Modality

class EndpointProbe:
    """Simulates endpoint telemetry (process, identity, posture)."""
    async def stream(self):
        while True:
            yield RawEvent(
                source="endpoint",
                modality=Modality.IDENTITY,
                payload={
                    "host": socket.gethostname(),
                    "os": platform.system(),
                    "user": random.choice(["alice", "bob", "svc-web", "admin"]),
                    "process": random.choice(["chrome", "powershell", "ssh", "curl"]),
                    "posture_score": round(random.random(), 2),
                },
            )
            await asyncio.sleep(1.5)
