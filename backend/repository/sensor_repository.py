import sqlite3
from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from config.settings import settings


class SensorRepository(BaseSensorRepository):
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
                    ldr INTEGER NOT NULL DEFAULT 0,
                    lux INTEGER NOT NULL DEFAULT 0,
                    zone TEXT NOT NULL DEFAULT '',
                    mode TEXT NOT NULL DEFAULT '',
                    score INTEGER NOT NULL DEFAULT 0,
                    timestamp TEXT NOT NULL
                )
            """)
            for col, coltype in [("ldr", "INTEGER"), ("lux", "INTEGER"), ("zone", "TEXT"), ("mode", "TEXT"), ("score", "INTEGER")]:
                try:
                    conn.execute(f"ALTER TABLE sensor_readings ADD COLUMN {col} {coltype} NOT NULL DEFAULT 0")
                except sqlite3.OperationalError:
                    pass

    def save(self, reading: SensorReading) -> SensorReading:
        with self._get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO sensor_readings (temperature, humidity, ldr, lux, zone, mode, score, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (reading.temperature, reading.humidity, reading.ldr, reading.lux,
                 reading.zone, reading.mode, reading.score, reading.timestamp)
            )
            reading.id = cursor.lastrowid
        return reading

    def get_all(self, limit: int = 100) -> list[SensorReading]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, temperature, humidity, ldr, lux, zone, mode, score, timestamp FROM sensor_readings ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [
            SensorReading(id=r[0], temperature=r[1], humidity=r[2], ldr=r[3], lux=r[4],
                          zone=r[5], mode=r[6], score=r[7], timestamp=r[8])
            for r in rows
        ]

    def get_latest(self) -> SensorReading | None:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id, temperature, humidity, ldr, lux, zone, mode, score, timestamp FROM sensor_readings ORDER BY id DESC LIMIT 1"
            ).fetchone()
        if row:
            return SensorReading(id=row[0], temperature=row[1], humidity=row[2], ldr=row[3], lux=row[4],
                                 zone=row[5], mode=row[6], score=row[7], timestamp=row[8])
        return None

    def get_count(self) -> int:
        with self._get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) FROM sensor_readings").fetchone()
        return row[0]
