"""Perceive→reason→act→observe loop; LLM-swappable, deterministic fallback."""
from __future__ import annotations
from ncs.cyberrange.tools import ModeledTools
from ncs.cyberrange.twin import CyberTwin


class AutonomousAttacker:
    def __init__(self, twin: CyberTwin, llm=None):
        self.twin = twin
        self.tools = ModeledTools(twin)
        self.llm = llm
        self.trace: list[dict] = []

    def _perceive(self) -> dict:
        return self.twin.state()

    def _reason(self, state: dict) -> str:
        if self.llm:
            # real implementation would prompt the LLM with state + tool schema
            pass
        # deterministic: BFS toward crown jewel
        if self.twin.crown_jewel not in self.twin.compromised:
            for src in list(self.twin.compromised) + ["gw"]:
                for dst in self.twin.g.successors(src) if src in self.twin.g else []:
                    # V4 cure (declared, Dec 13, 2026): also skip destinations
                    # already compromised. As pasted, _reason kept returning
                    # the first compromised node's first successor — once that
                    # target was taken, the attacker re-issued the same no-op
                    # lateral move forever, and whether it ever progressed
                    # depended on set iteration order (hash seed). One added
                    # condition; the loop is now deterministic.
                    if dst not in self.twin.isolated and dst not in self.twin.compromised:
                        return f"move:{src}->{dst}"
        return "loot:crown"

    def _act(self, decision: str) -> dict:
        if decision.startswith("move:"):
            _, path = decision.split(":", 1)
            src, dst = path.split("->")
            if src not in self.twin.compromised:
                return self.tools.exploit(src, dst)
            return self.tools.lateral_move(src, dst)
        if decision.startswith("loot:"):
            return self.tools.loot(self.twin.crown_jewel)
        return {"error": "unknown action"}

    def run(self, max_steps: int = 10) -> dict:
        for _ in range(max_steps):
            state = self._perceive()
            decision = self._reason(state)
            obs = self._act(decision)
            self.trace.append({"decision": decision, "observation": obs})
            if state.get("crown_jewel_reached"):
                break
        return {"trace": self.trace, "final_state": self.twin.state()}
