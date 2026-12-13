"""RollMAS-inspired debate: vector-space action negotiation + redundancy control."""
from __future__ import annotations
import numpy as np
from ncs.debate.base import DebateAgent, DebatePosition
from ncs.core.events import ThreatVerdict, RiskSignal
from ncs.llm.base import LLMProvider, SYSTEM_PROMPT


DEBATE_SYSTEM = """You are one of three SOC analysts debating a threat verdict.
Given the verdict and prior positions, state:
1. Your verdict: attack / benign / uncertain
2. Confidence: 0.0–1.0
3. One-sentence rationale
4. Recommended action (isolate / monitor / restore / ignore)

Be decisive. If prior positions disagree with you, explain why in one clause.
"""


class LLMDebateAgent:
    def __init__(self, agent_id: str, persona: str, provider: LLMProvider):
        self.id = agent_id
        self.persona = persona
        self.provider = provider

    async def argue(self, verdict: ThreatVerdict, signals: list[RiskSignal],
                    prior: list[DebatePosition] | None = None) -> DebatePosition:
        ctx = f"VERDICT: severity={verdict.severity.value} score={verdict.score:.2f} novelty={verdict.novelty:.2f}\n"
        ctx += f"Signals: {[(s.modality.value, round(s.score,2)) for s in signals]}\n"
        if prior:
            ctx += "Prior positions:\n" + "\n".join(
                f"- {p.agent_id}: {p.verdict} (conf={p.confidence:.2f}) — {p.rationale}"
                for p in prior
            )
        text = await self.provider.complete(
            DEBATE_SYSTEM + f"\nYour persona: {self.persona}", ctx, max_tokens=200
        )
        # crude parse — real impl would use structured output
        low = text.lower()
        v = "attack" if "attack" in low else ("benign" if "benign" in low else "uncertain")
        action = next((a for a in ["isolate", "monitor", "restore", "ignore"] if a in low), None)
        conf = 0.7 if v != "uncertain" else 0.4
        # deterministic embedding for negotiation (hash persona + verdict)
        emb = np.array([
            hash(self.persona) % 100 / 100.0,
            {"attack": 1.0, "benign": 0.0, "uncertain": 0.5}[v],
            conf,
        ]).tolist()
        return DebatePosition(self.id, v, conf, text[:300], action, emb)


def negotiate(positions: list[DebatePosition], rounds: int = 3) -> DebatePosition:
    """Vector-space negotiation: iteratively pull positions toward consensus.

    Mirrors RollMAS's signal synchronization[reference:8].
    """
    if not positions:
        raise ValueError("no positions")
    embs = np.stack([np.array(p.embedding) for p in positions])
    # adjacency = cosine similarity
    norm = embs / (np.linalg.norm(embs, axis=1, keepdims=True) + 1e-9)
    adj = norm @ norm.T
    np.fill_diagonal(adj, 0.0)
    for _ in range(rounds):
        # each agent moves toward weighted mean of neighbors
        embs = 0.5 * embs + 0.5 * (adj @ embs) / (adj.sum(axis=1, keepdims=True) + 1e-9)
    # pick position whose final embedding is closest to the consensus centroid
    centroid = embs.mean(axis=0)
    dists = np.linalg.norm(embs - centroid, axis=1)
    winner_idx = int(np.argmin(dists))
    winner = positions[winner_idx]
    # confidence = mean confidence weighted by adjacency centrality
    centrality = adj.sum(axis=1) / adj.sum()
    winner.confidence = float(np.dot([p.confidence for p in positions], centrality))
    return winner
