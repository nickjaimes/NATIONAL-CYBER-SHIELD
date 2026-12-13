"""Scheduler: run autonomous red-team rounds continuously, feed gaps back."""
from __future__ import annotations
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from ncs.redteam.scenarios import ALL
from ncs.redteam.autonomous import AutonomousRedAgent
from ncs.agents.detection_agent import DetectionAgent
from ncs.core.logging import get_logger

log = get_logger("redteam.continuous")


class ContinuousRedTeam:
    def __init__(self, interval_min: int = 60):
        self.scheduler = AsyncIOScheduler()
        self.agent = AutonomousRedAgent()
        self.detector = DetectionAgent()
        self.history: list = []
        self.interval_min = interval_min

    async def _round(self):
        for factory in ALL:
            scn = factory()
            report = await self.agent.run(scn, self.detector)
            self.history.append(report)
            log.info("redteam_round", scenario=report.scenario_name,
                     detected=report.detected, ttd=round(report.ttd, 3),
                     rule=report.synthesized_rule)
            # In production: push `report.synthesized_rule` to the SIEM
            # (see soar/ section) or into a detection-as-code repo.

    def start(self):
        self.scheduler.add_job(self._round, "interval", minutes=self.interval_min)
        self.scheduler.start()
        log.info("continuous_redteam_started", interval_min=self.interval_min)

    def stop(self):
        self.scheduler.shutdown(wait=False)
