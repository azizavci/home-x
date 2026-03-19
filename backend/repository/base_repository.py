from abc import ABC, abstractmethod
from domain.models import SensorReading


class BaseSensorRepository(ABC):
    """Repository interface.

    All repositories inherit from this class.
    The service layer recognizes this interface, not whether it's SQLite or MongoDB.

    ABC = Abstract Base Class
    @abstractmethod = means "you must implement this method in the subclass".
    """

    @abstractmethod
    def save(self, reading: SensorReading) -> SensorReading:
        pass

    @abstractmethod
    def get_all(self, limit: int = 100) -> list[SensorReading]:
        pass

    @abstractmethod
    def get_latest(self) -> SensorReading | None:
        pass

    @abstractmethod
    def get_count(self) -> int:
        pass
