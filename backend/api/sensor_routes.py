from flask import Blueprint, jsonify, request
from service.sensor_service import SensorService
from arduino_reader.reader import ArduinoReader

sensor_bp = Blueprint("sensor", __name__)
sensor_service = SensorService()


@sensor_bp.route("/")
def index():
    return jsonify({"message": "Smart Home API is running!", "endpoints": ["/veriler", "/son", "/istatistik", "/durum"]})


@sensor_bp.route("/veriler")
def get_all():
    limit = request.args.get("limit", 100, type=int)
    return jsonify(sensor_service.get_all_readings(limit))


@sensor_bp.route("/son")
def get_latest():
    reading = sensor_service.get_latest_reading()
    if reading:
        return jsonify(reading)
    return jsonify({"message": "No data yet"}), 404


@sensor_bp.route("/istatistik")
def get_stats():
    return jsonify(sensor_service.get_stats())


@sensor_bp.route("/durum")
def get_status():
    return jsonify({"arduino_connected": ArduinoReader.arduino_connected})
