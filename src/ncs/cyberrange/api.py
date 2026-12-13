"""FastAPI cyber-range: /state, /run, WebSocket live trace."""
from fastapi import FastAPI, WebSocket
from ncs.cyberrange.twin import CyberTwin
from ncs.cyberrange.attacker import AutonomousAttacker

app = FastAPI(title="NCS Cyber Range")
_twin = CyberTwin()
_attacker = AutonomousAttacker(_twin)


@app.get("/state")
async def state(): return _twin.state()


@app.post("/run")
async def run(max_steps: int = 10):
    _twin.reset()
    result = _attacker.run(max_steps)
    return result


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    _twin.reset()
    for i in range(10):
        s = _twin.state()
        decision = _attacker._reason(s)
        obs = _attacker._act(decision)
        await websocket.send_json({"step": i, "decision": decision,
                                   "obs": obs, "state": _twin.state()})
        if s.get("crown_jewel_reached"):
            break
    await websocket.close()
