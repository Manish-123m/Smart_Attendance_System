import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart_attendance_secret_2024')
    DATABASE = os.path.join(os.path.dirname(__file__), 'database.db')
    QR_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'qrcodes')

    # Flask-Mail config (optional — fill your SMTP details)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'your_app_password')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
