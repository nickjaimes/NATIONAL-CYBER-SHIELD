from abc import ABC, abstractmethod
from ncs.core.events import RawEvent

class Ingestor(ABC):
    @abstractmethod
    async def stream(self):
        """Yield RawEvent instances."""
        ...
