import random
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

from app import create_app
from extensions import db, init_cipher
from models import User, EmergencyCall, Role

load_dotenv()


def seed():
    app = create_app()
    with app.app_context():
        init_cipher(os.getenv("ENCRYPTION_KEY"))

        roles_data = [
            ("client1", "client1@example.com", "+79001112233", Role.CLIENT),
            ("disp1", "disp1@example.com", "+79002223344", Role.EMPLOYEE),
            ("admin", "admin@example.com", "+79003334455", Role.ADMIN),
        ]

        for u_name, u_email, u_phone, u_role in roles_data:
            if not User.query.filter_by(username=u_name).first():
                u = User(username=u_name, email=u_email, role=u_role)
                u.set_password("password123")
                u.set_phone(u_phone)
                db.session.add(u)
        db.session.commit()
        print("Пользователи добавлены")


if __name__ == "__main__":
    seed()