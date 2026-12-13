import asyncio
from ncs.redteam.continuous import ContinuousRedTeam

async def main():
    crt = ContinuousRedTeam(interval_min=1)
    crt.start()
    await asyncio.sleep(65)   # run ~1 round
    crt.stop()

if __name__ == "__main__":
    asyncio.run(main())
