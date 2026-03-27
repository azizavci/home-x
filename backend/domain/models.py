from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SensorReading:
    """A single reading from the sensor."""
    temperature: float
    humidity: float
    ldr: int = 0
    lux: int = 0
    zone: str = ""
    mode: str = ""
    score: int = 0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    id: int | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "ldr": self.ldr,
            "lux": self.lux,
            "zone": self.zone,
            "mode": self.mode,
            "score": self.score,
            "timestamp": self.timestamp,
        }

    def is_valid(self) -> bool:
        return (0 <= self.temperature <= 50) and (20 <= self.humidity <= 90)
