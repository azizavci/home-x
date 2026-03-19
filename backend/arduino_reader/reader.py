import serial
import time
import random
from service.sensor_service import SensorService
from config.settings import settings


class ArduinoReader:
    """Reads data from Arduino via serial port.

    Runs in a background thread, sends the CSV line it reads
    to SensorService.
    If Arduino is not connected, simulator mode activates.
    """

    arduino_connected: bool = False

    def __init__(self, service: SensorService = None):
        self.service = service or SensorService()
        self.running = False

    def start(self):
        """Start reading. This method should be called inside a thread."""
        self.running = True

        try:
            ser = serial.Serial(settings.ARDUINO_PORT, settings.BAUD_RATE, timeout=2)
            time.sleep(2)  # Wait for Arduino reset
            ArduinoReader.arduino_connected = True
            print(f"Arduino connected: {settings.ARDUINO_PORT}")

            while self.running:
                line = ser.readline().decode("utf-8").strip()

                if not line or line.startswith("DHT11"):
                    continue

                reading = self.service.parse_csv_and_save(line)
                if reading:
                    print(f"Saved: {reading.to_dict()}")

        except serial.SerialException as e:
            ArduinoReader.arduino_connected = False
            print(f"Arduino not found: {e}")
            print(f"Simulator mode disabled. No data will be recorded without Arduino.")

    def _simulate(self):
        """Generates fake sensor data when Arduino is not connected."""
        counter = 1
        temperature = 22.0
        humidity = 55.0

        while self.running:
            try:
                temperature = round(temperature + random.uniform(-0.5, 0.5), 2)
                humidity = round(humidity + random.uniform(-1.0, 1.0), 2)
                temperature = max(15.0, min(35.0, temperature))
                humidity = max(30.0, min(80.0, humidity))

                csv_line = f"{counter},{temperature},{humidity},{counter * 3000}"
                reading = self.service.parse_csv_and_save(csv_line)
                if reading:
                    print(f"[SIM] Saved: {reading.to_dict()}")

                counter += 1
            except Exception as e:
                print(f"[SIM] Error: {e}, retrying in 5 seconds...")
                time.sleep(5)
                continue

            time.sleep(3)

    def stop(self):
        self.running = False
