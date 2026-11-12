from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from cryptography.fernet import Fernet

db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
csrf = CSRFProtect()

cipher_suite = None

def init_cipher(key: str):
    global cipher_suite
    cipher_suite = Fernet(key.encode() if isinstance(key, str) else key)