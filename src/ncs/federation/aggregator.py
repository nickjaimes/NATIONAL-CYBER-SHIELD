"""Federated aggregator with differential-privacy noise injection."""
from fastapi import FastAPI
from pydantic import BaseModel
import numpy as np

app = FastAPI(title="NCS FL Aggregator")

class Update(BaseModel):
    client_id: str
    weights: list[float]
    n_samples: int

class RoundState:
    def __init__(self):
        self.updates: list[Update] = []
        self.round = 0

state = RoundState()

@app.post("/update")
async def push(u: Update):
    state.updates.append(u)
    return {"accepted": True, "pending": len(state.updates)}

@app.post("/aggregate")
async def aggregate(epsilon: float = 1.0):
    if not state.updates:
        return {"error": "no updates"}
    dim = len(state.updates[0].weights)
    agg = np.zeros(dim)
    total = sum(u.n_samples for u in state.updates)
    for u in state.updates:
        w = np.array(u.weights)
        # DP Laplace noise (epsilon-DP on each coord)
        noise = np.random.laplace(0, 1.0 / epsilon, dim)
        agg += (u.n_samples / total) * (w + noise)
    state.updates.clear()
    state.round += 1
    return {"round": state.round, "global_weights": agg.tolist()}
