import os


class Settings:
    # Arduino
    ARDUINO_PORT = os.getenv("ARDUINO_PORT", "COM5")
    BAUD_RATE = int(os.getenv("BAUD_RATE", "9600"))

    # Database selection: "sqlite" or "mongo"
    DB_TYPE = os.getenv("DB_TYPE", "mongo")

    # SQLite
    DB_PATH = os.getenv("DB_PATH", "home-x.db")

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "home-x")

    # Flask
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"


settings = Settings()
