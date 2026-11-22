import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="postgresql+psycopg",
        username="postgres",
        password=os.getenv("DB_PASSWORD"),
        host="localhost",
        port=5432,
        database="emergency_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_SAMESITE = "Lax"
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
    WTF_CSRF_ENABLED = True