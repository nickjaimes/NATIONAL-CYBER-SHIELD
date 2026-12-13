import asyncio, random, argparse
from ncs.core.events import RawEvent, Modality
from ncs.core.logging import get_logger, configure_logging

log = get_logger("ingest.network")

class NetworkTap:
    def __init__(self, rate_hz: float = 2.0):
        self.rate_hz = rate_hz
        self._hosts = [f"10.0.{i}.{j}" for i in range(3) for j in range(10, 20)]

    async def stream(self):
        interval = 1.0 / self.rate_hz
        while True:
            src, dst = random.sample(self._hosts, 2)
            yield RawEvent(
                source="network-tap",
                modality=Modality.NETWORK,
                payload={
                    "src": src, "dst": dst,
                    "port": random.choice([22, 80, 443, 445, 3389]),
                    "bytes": random.randint(100, 5_000_000),
                    "proto": random.choice(["tcp", "udp"]),
                    "flags": random.choice(["S", "SA", "A", "F"]),
                },
            )
            await asyncio.sleep(interval)

async def main(mode: str = "edge"):
    configure_logging()
    tap = NetworkTap()
    async for ev in tap.stream():
        log.info("event", modality=ev.modality.value, src=ev.payload["src"], dst=ev.payload["dst"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="edge")
    args = ap.parse_args()
    asyncio.run(main(args.mode))
