import sqlite3
from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from config.settings import settings


class SensorRepository(BaseSensorRepository):
    """SQLite implementation.

    Implements the BaseSensorRepository interface.
    The MongoDB version will implement the same methods.
    """

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DB_PATH
        self._create_table()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _create_table(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    temperature REAL NOT NULL,
                    humidity REAL NOT NULL,
                    arduino_ms INTEGER NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)

    def save(self, reading: SensorReading) -> SensorReading:
        """Saves a single reading to the database."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO sensor_readings (temperature, humidity, arduino_ms, timestamp)
                   VALUES (?, ?, ?, ?)""",
                (reading.temperature, reading.humidity, reading.arduino_ms, reading.timestamp)
            )
            reading.id = cursor.lastrowid
        return reading

    def get_all(self, limit: int = 100) -> list[SensorReading]:
        """Returns the last N readings (newest to oldest)."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, temperature, humidity, arduino_ms, timestamp FROM sensor_readings ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()

        return [
            SensorReading(id=r[0], temperature=r[1], humidity=r[2], arduino_ms=r[3], timestamp=r[4])
            for r in rows
        ]

    def get_latest(self) -> SensorReading | None:
        """Returns the most recent reading."""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id, temperature, humidity, arduino_ms, timestamp FROM sensor_readings ORDER BY id DESC LIMIT 1"
            ).fetchone()

        if row:
            return SensorReading(id=row[0], temperature=row[1], humidity=row[2], arduino_ms=row[3], timestamp=row[4])
        return None

    def get_count(self) -> int:
        """Returns the total record count."""
        with self._get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) FROM sensor_readings").fetchone()
        return row[0]
