import asyncio, json
from ncs.redteam.harness import run_all

async def main():
    report = await run_all()
    print(json.dumps(report.summary(), indent=2))

if __name__ == "__main__":
    asyncio.run(main())
