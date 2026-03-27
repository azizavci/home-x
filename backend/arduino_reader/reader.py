import serial
import time
from service.sensor_service import SensorService
from config.settings import settings


class ArduinoReader:
    arduino_connected: bool = False

    def __init__(self, service: SensorService = None):
        self.service = service or SensorService()
        self.running = False

    def start(self):
        self.running = True
        try:
            ser = serial.Serial(settings.ARDUINO_PORT, settings.BAUD_RATE, timeout=2)
            time.sleep(2)
            ArduinoReader.arduino_connected = True
            print(f"Arduino connected: {settings.ARDUINO_PORT}")

            while self.running:
                try:
                    line = ser.readline().decode("utf-8").strip()

                    if not line or not line[0].isdigit():
                        continue

                    print(f"[RAW] {line}")
                    reading = self.service.parse_csv_and_save(line)
                    if reading:
                        print(f"[OK]  id={reading.id} | {reading.temperature}C | {reading.humidity}% | ldr={reading.ldr} | lux={reading.lux} | zone={reading.zone} | mode={reading.mode} | score={reading.score}")
                except Exception as e:
                    print(f"Read error: {e}")

        except serial.SerialException as e:
            ArduinoReader.arduino_connected = False
            print(f"Arduino not found: {e}")
            print("No data will be recorded without Arduino.")

    def stop(self):
        self.running = False
