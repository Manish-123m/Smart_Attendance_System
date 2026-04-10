import os
from flask import Flask
from config import Config
from models.models import init_db

# ── Blueprints ──
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.attendance import attendance_bp
from routes.report import report_bp
from routes.student import student_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure QR folder exists
    os.makedirs(Config.QR_FOLDER, exist_ok=True)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(student_bp)

    return app


if __name__ == '__main__':
    app = create_app()
    init_db()
    print("🚀 SmartAttend running at http://127.0.0.1:5000")
    print("   Admin login  → username: admin   | password: admin123")
    print("   Teacher login→ username: teacher | password: teacher123")
    app.run(debug=True, host='0.0.0.0', port=5000)
