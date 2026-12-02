import os
import urllib.parse
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "rec-canteen-connect-secure-secret-key-2026")
    
    # Primary: MySQL Database (default: 127.0.0.1:3306 / rec_canteen_db)
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "Bharath@123")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "rec_canteen_db")

    _encoded_mysql_pw = urllib.parse.quote_plus(MYSQL_PASSWORD)
    DEFAULT_MYSQL_URL = f"mysql+pymysql://{MYSQL_USER}:{_encoded_mysql_pw}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"

    # Database URL: defaults to MySQL; fallback to SQLite if offline
    DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_MYSQL_URL)
    
    # Authorized Admin Email Allowlist (STRICT ENFORCEMENT)
    # Only these two accounts can ever access /admin or administrative APIs
    ADMIN_EMAILS = [
        os.getenv("ADMIN_1_EMAIL", "bharath.s.2025.csd@rajalakshmi.edu.in").strip().lower(),
        os.getenv("ADMIN_2_EMAIL", "abdulrahim.u.2025.csd@rajalakshmi.edu.in").strip().lower()
    ]
    
    # Default initial passwords for provisioning if database is fresh
    ADMIN_1_PASSWORD = os.getenv("ADMIN_1_PASSWORD", "251701009")
    ADMIN_2_PASSWORD = os.getenv("ADMIN_2_PASSWORD", "251701001")
    
    # Session Configuration (Dual-Session System)
    SESSION_COOKIE_NAME = "rec_student_session"
    STUDENT_COOKIE_NAME = "rec_student_session"
    ADMIN_COOKIE_NAME = "rec_admin_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Set to True on HTTPS in production
    PERMANENT_SESSION_LIFETIME = 86400  # 24 hours
    
    # Asset Directories
    FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
    UPLOAD_FOLDER = os.path.join(FRONTEND_DIR, "images", "uploads")
    QR_FOLDER = os.path.join(FRONTEND_DIR, "images", "qr")
    
    PORT = int(os.getenv("PORT", 5000))
    DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1")
