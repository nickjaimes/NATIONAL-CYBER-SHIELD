from abc import ABC, abstractmethod
from ncs.core.events import RawEvent, RiskSignal

class ModalityProcessor(ABC):
    name: str
    @abstractmethod
    def score(self, event: RawEvent) -> RiskSignal: ...
