from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from repository.factory import create_sensor_repository


class SensorService:
    """Business logic layer.

    Validates raw data from the API, converts it to a domain model,
    and saves it to the repository. The API layer doesn't know the database,
    the repository layer doesn't know the business rules.

    Does NOT know whether the repository is SQLite or MongoDB.
    Only recognizes the BaseSensorRepository interface.
    """

    def __init__(self, repository: BaseSensorRepository = None):
        self.repository = repository or create_sensor_repository()

    def parse_csv_and_save(self, csv_line: str) -> SensorReading | None:
        """Parses and saves the CSV line coming from Arduino.

        Format: id,temperature,humidity,ms
        Example: 1,24.00,45.00,2001
        """
        try:
            parts = csv_line.strip().split(",")
            if len(parts) != 4 or parts[0] == "ERROR":
                return None

            reading = SensorReading(
                temperature=float(parts[1]),
                humidity=float(parts[2]),
                arduino_ms=int(parts[3]),
            )

            if not reading.is_valid():
                print(f"Invalid data: {csv_line}")
                return None

            return self.repository.save(reading)

        except (ValueError, IndexError) as e:
            print(f"Parse error: {e} | Line: {csv_line}")
            return None

    def get_all_readings(self, limit: int = 100) -> list[dict]:
        """Returns all readings as a list of dicts."""
        readings = self.repository.get_all(limit)
        return [r.to_dict() for r in readings]

    def get_latest_reading(self) -> dict | None:
        """Returns the latest reading as a dict."""
        reading = self.repository.get_latest()
        return reading.to_dict() if reading else None

    def get_stats(self) -> dict:
        """Basic statistics."""
        readings = self.repository.get_all(limit=50)
        if not readings:
            return {"message": "No data yet"}

        temperatures = [r.temperature for r in readings]
        humidities = [r.humidity for r in readings]

        return {
            "total_records": self.repository.get_count(),
            "last_50_avg_temperature": round(sum(temperatures) / len(temperatures), 1),
            "last_50_avg_humidity": round(sum(humidities) / len(humidities), 1),
            "min_temperature": min(temperatures),
            "max_temperature": max(temperatures),
        }
