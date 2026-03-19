from repository.base_repository import BaseSensorRepository
from config.settings import settings


def create_sensor_repository() -> BaseSensorRepository:
    """Creates the correct repository based on settings.

    Factory Pattern: centralizes object creation logic in one place.
    Returns MongoDB if settings.DB_TYPE = "mongo", SQLite otherwise.

    The service layer calls this function and works without knowing
    which database is being used.
    """

    if settings.DB_TYPE == "mongo":
        from repository.mongo_repository import MongoSensorRepository
        print(f"Database: MongoDB ({settings.MONGO_URI}/{settings.MONGO_DB_NAME})")
        return MongoSensorRepository()

    else:
        from repository.sensor_repository import SensorRepository
        print(f"Database: SQLite ({settings.DB_PATH})")
        return SensorRepository()
