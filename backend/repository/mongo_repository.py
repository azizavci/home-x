from pymongo import MongoClient, DESCENDING
from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from config.settings import settings


class MongoSensorRepository(BaseSensorRepository):
    """MongoDB implementation.

    Implements the BaseSensorRepository interface.
    Has the same methods as the SQLite version, only the infrastructure differs.

    MongoDB concepts:
    - Database   = file in SQLite (home-x.db)
    - Collection = table in SQLite (sensor_readings)
    - Document   = row in SQLite (one reading record)
    - Document structure is JSON-like (BSON): {"temperature": 24.0, "humidity": 45.0, ...}
    """

    def __init__(self, mongo_uri: str = None, db_name: str = None):
        self.client = MongoClient(mongo_uri or settings.MONGO_URI)
        self.db = self.client[db_name or settings.MONGO_DB_NAME]
        self.collection = self.db["sensor_readings"]

        # Counter collection: for auto-incrementing ID
        # MongoDB's own _id is ObjectId format (e.g. "507f1f77bcf86cd799439011")
        # We want simple numeric IDs on the frontend (1, 2, 3...)
        self.counters = self.db["counters"]
        if self.counters.find_one({"_id": "reading_id"}) is None:
            self.counters.insert_one({"_id": "reading_id", "seq": 0})

    def _next_id(self) -> int:
        """Generates an auto-incrementing ID (like AUTOINCREMENT in SQLite)."""
        result = self.counters.find_one_and_update(
            {"_id": "reading_id"},
            {"$inc": {"seq": 1}},       # increment seq by 1
            return_document=True         # return the updated document
        )
        return result["seq"]

    def save(self, reading: SensorReading) -> SensorReading:
        """Saves a single reading to MongoDB."""
        reading.id = self._next_id()

        doc = {
            "_id": reading.id,           # use our own ID instead of MongoDB's
            "temperature": reading.temperature,
            "humidity": reading.humidity,
            "arduino_ms": reading.arduino_ms,
            "timestamp": reading.timestamp,
        }
        self.collection.insert_one(doc)
        return reading

    def get_all(self, limit: int = 100) -> list[SensorReading]:
        """Returns the last N readings (newest to oldest)."""
        cursor = self.collection.find().sort("_id", DESCENDING).limit(limit)

        return [
            SensorReading(
                id=doc["_id"],
                temperature=doc["temperature"],
                humidity=doc["humidity"],
                arduino_ms=doc["arduino_ms"],
                timestamp=doc["timestamp"],
            )
            for doc in cursor
        ]

    def get_latest(self) -> SensorReading | None:
        """Returns the most recent reading."""
        doc = self.collection.find_one(sort=[("_id", DESCENDING)])

        if doc:
            return SensorReading(
                id=doc["_id"],
                temperature=doc["temperature"],
                humidity=doc["humidity"],
                arduino_ms=doc["arduino_ms"],
                timestamp=doc["timestamp"],
            )
        return None

    def get_count(self) -> int:
        """Returns the total record count."""
        return self.collection.count_documents({})
