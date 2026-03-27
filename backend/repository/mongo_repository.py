from pymongo import MongoClient, DESCENDING
from domain.models import SensorReading
from repository.base_repository import BaseSensorRepository
from config.settings import settings


class MongoSensorRepository(BaseSensorRepository):
    def __init__(self, mongo_uri: str = None, db_name: str = None):
        self.client = MongoClient(mongo_uri or settings.MONGO_URI)
        self.db = self.client[db_name or settings.MONGO_DB_NAME]
        self.collection = self.db["sensor_readings"]
        self.counters = self.db["counters"]
        if self.counters.find_one({"_id": "reading_id"}) is None:
            self.counters.insert_one({"_id": "reading_id", "seq": 0})

    def _next_id(self) -> int:
        result = self.counters.find_one_and_update(
            {"_id": "reading_id"},
            {"$inc": {"seq": 1}},
            return_document=True
        )
        return result["seq"]

    def save(self, reading: SensorReading) -> SensorReading:
        reading.id = self._next_id()
        doc = {
            "_id": reading.id,
            "temperature": reading.temperature,
            "humidity": reading.humidity,
            "ldr": reading.ldr,
            "lux": reading.lux,
            "zone": reading.zone,
            "mode": reading.mode,
            "score": reading.score,
            "timestamp": reading.timestamp,
        }
        self.collection.insert_one(doc)
        return reading

    def get_all(self, limit: int = 100) -> list[SensorReading]:
        cursor = self.collection.find().sort("_id", DESCENDING).limit(limit)
        return [
            SensorReading(
                id=doc["_id"],
                temperature=doc["temperature"],
                humidity=doc["humidity"],
                ldr=doc.get("ldr", 0),
                lux=doc.get("lux", 0),
                zone=doc.get("zone", ""),
                mode=doc.get("mode", ""),
                score=doc.get("score", 0),
                timestamp=doc["timestamp"],
            )
            for doc in cursor
        ]

    def get_latest(self) -> SensorReading | None:
        doc = self.collection.find_one(sort=[("_id", DESCENDING)])
        if doc:
            return SensorReading(
                id=doc["_id"],
                temperature=doc["temperature"],
                humidity=doc["humidity"],
                ldr=doc.get("ldr", 0),
                lux=doc.get("lux", 0),
                zone=doc.get("zone", ""),
                mode=doc.get("mode", ""),
                score=doc.get("score", 0),
                timestamp=doc["timestamp"],
            )
        return None

    def get_count(self) -> int:
        return self.collection.count_documents({})
