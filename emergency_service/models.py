from datetime import datetime, timezone, timedelta
from flask_login import UserMixin
import extensions
from extensions import db, bcrypt, login_manager

# Настраиваем часовой пояс UTC+3 (Москва)
LOCAL_TZ = timezone(timedelta(hours=3))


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
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(LOCAL_TZ))

    # Связь с вызовами (та самая строка, которую мы потеряли)
    calls = db.relationship("EmergencyCall", backref="author", lazy="dynamic")

    def set_password(self, password: str):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def set_phone(self, phone: str):
        self.phone_encrypted = extensions.cipher_suite.encrypt(phone.encode())

    def get_phone(self) -> str | None:
        if self.phone_encrypted:
            return extensions.cipher_suite.decrypt(self.phone_encrypted).decode()
        return None

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMIN

    @property
    def is_employee(self) -> bool:
        return self.role in (Role.EMPLOYEE, Role.ADMIN)


class EmergencyCall(db.Model):
    __tablename__ = "emergency_calls"
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.Text, nullable=False)
    location_encrypted = db.Column(db.LargeBinary, nullable=False)
    status = db.Column(db.String(20), default="pending")
    priority = db.Column(db.String(10), default="normal")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(LOCAL_TZ), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # Словари для перевода
    STATUS_TRANSLATIONS = {
        "pending": "Ожидает",
        "en_route": "Бригада в пути",
        "arrived": "На месте",
        "closed": "Закрыт"
    }
    PRIORITY_TRANSLATIONS = {
        "normal": "Обычный",
        "urgent": "Срочный"
    }

    @property
    def status_ru(self):
        return self.STATUS_TRANSLATIONS.get(self.status, self.status)

    @property
    def priority_ru(self):
        return self.PRIORITY_TRANSLATIONS.get(self.priority, self.priority)

    def set_location(self, location: str):
        self.location_encrypted = extensions.cipher_suite.encrypt(location.encode())

    def get_location(self) -> str:
        return extensions.cipher_suite.decrypt(self.location_encrypted).decode()


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(LOCAL_TZ), index=True)


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))