"""Run one multi-agent debate on a sample HIGH verdict.

Created Dec 13, 2026 from the inline `python -c` debate snippet in the V3
package's run instructions (the V3 tree lists this script but the paste gave
no file content for it) — declared in BUILD-TEST-REPORT-V3.md.
"""
import asyncio
from ncs.debate.orchestrator import DebateOrchestrator
from ncs.core.events import ThreatVerdict, RiskSignal, Modality, Severity

v = ThreatVerdict(event_ids=['e1'], severity=Severity.HIGH, score=0.8, novelty=0.3, explanation='test')
s = [RiskSignal(event_id='e1', modality=Modality.NETWORK, score=0.8, confidence=0.9)]
print(asyncio.run(DebateOrchestrator().debate(v, s)))
