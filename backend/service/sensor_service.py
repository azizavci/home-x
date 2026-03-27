from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from repository.factory import create_sensor_repository


class SensorService:
    def __init__(self, repository: BaseSensorRepository = None):
        self.repository = repository or create_sensor_repository()

    def parse_csv_and_save(self, csv_line: str) -> SensorReading | None:
        """Parses and saves the CSV line coming from Arduino.

        Format: id,ldr,lux,sicaklik,nem,zon,mod,puan
        Example: 1,341,333,26.90,44.40,Orta,Sohbet,88
        """
        try:
            parts = csv_line.strip().split(",")
            if len(parts) != 8:
                return None

            reading = SensorReading(
                ldr=int(parts[1]),
                lux=int(parts[2]),
                temperature=float(parts[3]),
                humidity=float(parts[4]),
                zone=parts[5],
                mode=parts[6],
                score=int(parts[7]),
            )

            if not reading.is_valid():
                print(f"Invalid data: {csv_line}")
                return None

            return self.repository.save(reading)

        except (ValueError, IndexError) as e:
            print(f"Parse error: {e} | Line: {csv_line}")
            return None

    def get_all_readings(self, limit: int = 100) -> list[dict]:
        readings = self.repository.get_all(limit)
        return [r.to_dict() for r in readings]

    def get_latest_reading(self) -> dict | None:
        reading = self.repository.get_latest()
        return reading.to_dict() if reading else None

    def get_stats(self) -> dict:
        readings = self.repository.get_all(limit=50)
        if not readings:
            return {"message": "No data yet"}

        temperatures = [r.temperature for r in readings]
        humidities = [r.humidity for r in readings]
        scores = [r.score for r in readings]
        luxes = [r.lux for r in readings]

        return {
            "total_records": self.repository.get_count(),
            "last_50_avg_temperature": round(sum(temperatures) / len(temperatures), 1),
            "last_50_avg_humidity": round(sum(humidities) / len(humidities), 1),
            "min_temperature": min(temperatures),
            "max_temperature": max(temperatures),
            "last_50_avg_lux": round(sum(luxes) / len(luxes)),
            "last_50_avg_score": round(sum(scores) / len(scores)),
        }
