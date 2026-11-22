from datetime import datetime
from flask_login import UserMixin
import extensions
from extensions import db, bcrypt, login_manager

class Role:
    CLIENT = "client"
    EMPLOYEE = "employee"
    ADMIN = "admin"

class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    phone_encrypted = db.Column(db.LargeBinary, nullable=True)
    role = db.Column(db.String(20), default=Role.CLIENT)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def set_phone(self, phone: str):
        self.phone_encrypted = extensions.cipher_suite.encrypt(phone.encode())

class EmergencyCall(db.Model):
    __tablename__ = "emergency_calls"
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.Text, nullable=False)
    location_encrypted = db.Column(db.LargeBinary, nullable=False)
    status = db.Column(db.String(20), default="pending")
    priority = db.Column(db.String(10), default="normal")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    def set_location(self, location: str):
        self.location_encrypted = extensions.cipher_suite.encrypt(location.encode())

class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))