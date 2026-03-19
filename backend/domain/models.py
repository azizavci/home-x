from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SensorReading:
    """A single reading from the sensor.

    This class has no library dependencies.
    It only answers the question: 'what is sensor data?'
    """
    temperature: float
    humidity: float
    arduino_ms: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    id: int | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "arduino_ms": self.arduino_ms,
            "timestamp": self.timestamp,
        }

    def is_valid(self) -> bool:
        """Basic validation: within DHT11 measurement range?"""
        return (0 <= self.temperature <= 50) and (20 <= self.humidity <= 90)
