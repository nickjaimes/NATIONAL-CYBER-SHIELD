"""Deterministic reasoner used when no LLM is reachable."""
from ncs.llm.base import LLMProvider
from ncs.core.events import ThreatVerdict, Severity


class FallbackReasoner:
    name = "fallback"

    async def complete(self, system: str, user: str, *, max_tokens: int = 400) -> str:
        # crude parse from prompt text to keep output aligned with real LLM
        top = "unknown"
        for line in user.splitlines():
            if "top" in line.lower() and "modality" in line.lower():
                top = line.split("=")[-1].strip()
        if "CRITICAL" in user or "HIGH" in user:
            action = "Isolate affected hosts and restore from latest verified PIT."
        elif "MEDIUM" in user:
            action = "Monitor and correlate with SIEM for 30 minutes."
        else:
            action = "No action; continue observation."
        return (
            f"**Assessment:** Fused verdict driven primarily by {top}.\n\n"
            f"**Evidence:** See modality attribution above.\n\n"
            f"**Recommended action:** {action}\n\n"
            f"**Confidence:** medium (rule-based fallback — no LLM available)."
        )
