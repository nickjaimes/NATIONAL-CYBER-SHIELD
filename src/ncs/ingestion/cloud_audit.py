import asyncio, random
from ncs.core.events import RawEvent, Modality

class CloudAudit:
    async def stream(self):
        while True:
            yield RawEvent(
                source="cloud-audit",
                modality=Modality.LOG,
                payload={
                    "action": random.choice(["CreateRole", "AttachPolicy", "GetSecret", "AssumeRole"]),
                    "principal": f"arn:aws:iam::123:user/u{random.randint(1,50)}",
                    "resource": f"arn:aws:s3:::bucket-{random.randint(1,20)}",
                    "status": random.choice(["Success", "Denied"]),
                },
            )
            await asyncio.sleep(1.2)
