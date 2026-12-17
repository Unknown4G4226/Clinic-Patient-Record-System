from pathlib import Path
import os
from dotenv import load_dotenv

# Load the project's .env file
load_dotenv(Path(__file__).resolve().parent / ".env")


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "replace-this-with-a-long-random-secret"
    )

    # MySQL / XAMPP MariaDB configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:change_me@127.0.0.1:3306/clinic_db?charset=utf8mb4"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Database connection settings
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
        "connect_args": {
            "charset": "utf8mb4"
        }
    }

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"

    # Maximum upload size: 8 MB
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
