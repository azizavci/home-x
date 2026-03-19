import threading
from flask import Flask, send_from_directory
from api.sensor_routes import sensor_bp
from arduino_reader.reader import ArduinoReader
from config.settings import settings
import os


def create_app() -> Flask:
    """Creates the Flask application (Factory Pattern)."""
    static_path = os.path.join(os.path.dirname(__file__), "static")
    app = Flask(__name__, static_folder=static_path)

    # CORS - allows the frontend to access the API
    @app.after_request
    def add_cors(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return response

    # API routes (with /api prefix)
    app.register_blueprint(sensor_bp, url_prefix="/api")

    # Serve frontend — index.html for root
    @app.route("/")
    def serve_frontend():
        return send_from_directory(static_path, "index.html")

    # Serve Vite's built assets (e.g. /assets/index-xxx.js, /assets/index-xxx.css)
    @app.route("/<path:filename>")
    def serve_static(filename):
        return send_from_directory(static_path, filename)

    return app


def main():
    app = create_app()

    # Start Arduino reader in the background
    reader = ArduinoReader()
    thread = threading.Thread(target=reader.start, daemon=True)
    thread.start()

    print(f"")
    print(f"  Smart Home Panel started!")
    print(f"  Panel:  http://localhost:{settings.FLASK_PORT}")
    print(f"  API:    http://localhost:{settings.FLASK_PORT}/api/veriler")
    print(f"")

    app.run(host="0.0.0.0", debug=settings.FLASK_DEBUG, port=settings.FLASK_PORT)


if __name__ == "__main__":
    main()
