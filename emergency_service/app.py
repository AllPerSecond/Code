from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, login_required, current_user
from config import Config
from extensions import db, bcrypt, login_manager, csrf, init_cipher
from models import User, EmergencyCall, AuditLog, Role
from forms import RegisterForm, LoginForm, CallForm, StatusForm, AdminUserForm


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "login"
    login_manager.login_message = "Требуется вход в систему"
    login_manager.session_protection = "strong"

    init_cipher(app.config["ENCRYPTION_KEY"])
    register_routes(app)

    with app.app_context():
        db.create_all()

    return app


def log_action(action: str, user_id: int | None = None):
    log = AuditLog(
        action=action,
        user_id=user_id or (current_user.id if current_user.is_authenticated else None),
        ip_address=request.remote_addr,
    )
    db.session.add(log)
    db.session.commit()


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role not in allowed_roles:
                log_action(f"FORBIDDEN access attempt to {request.path}")
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


def register_routes(app: Flask):
    @app.route("/")
    def home():
        return redirect(url_for("index"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(username=form.username.data).first():
                flash("Логин занят", "danger")
                return render_template("register.html", form=form)
            user = User(username=form.username.data, email=form.email.data, role=Role.CLIENT)
            user.set_password(form.password.data)
            user.set_phone(form.phone.data)
            db.session.add(user)
            db.session.commit()
            log_action("REGISTER", user.id)
            flash("Регистрация успешна.", "success")
            return redirect(url_for("login"))
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                log_action("LOGIN_SUCCESS")
                return redirect(url_for("index"))
            log_action(f"LOGIN_FAILED username={form.username.data}")
            flash("Неверный логин или пароль", "danger")
        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        log_action("LOGOUT")
        logout_user()
        return redirect(url_for("login"))

    @app.route("/index")
    @login_required
    def index():
        if current_user.role in (Role.EMPLOYEE, Role.ADMIN):
            calls = EmergencyCall.query.order_by(EmergencyCall.created_at.desc()).all()
        else:
            calls = current_user.calls.order_by(EmergencyCall.created_at.desc()).all()
        return render_template("index.html", calls=calls)

    @app.route("/call/new", methods=["GET", "POST"])
    @login_required
    def create_call():
        form = CallForm()
        if form.validate_on_submit():
            call = EmergencyCall(
                description=form.description.data,
                priority=form.priority.data,
                user_id=current_user.id
            )
            call.set_location(form.location.data)
            db.session.add(call)
            db.session.commit()
            log_action(f"CALL_CREATED id={call.id}")
            flash("Вызов зарегистрирован", "success")
            return redirect(url_for("index"))
        return render_template("create_call.html", form=form)

    @app.route("/call/<int:call_id>/status", methods=["POST"])
    @role_required(Role.EMPLOYEE, Role.ADMIN)
    def update_status(call_id: int):
        call = db.session.get(EmergencyCall, call_id) or abort(404)
        form = StatusForm()
        if form.validate_on_submit():
            old = call.status
            call.status = form.status.data
            db.session.commit()
            log_action(f"CALL_STATUS id={call.id}: {old} -> {call.status}")
            flash("Статус обновлён", "success")
        return redirect(url_for("index"))

    @app.route("/audit")
    @role_required(Role.ADMIN)
    def audit():
        logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(500).all()
        return render_template("audit.html", logs=logs)

    @app.route("/admin")
    @role_required(Role.ADMIN)
    def admin_panel():
        users = User.query.order_by(User.id).all()
        return render_template("admin.html", users=users)

    @app.route("/admin/user/<int:user_id>", methods=["POST"])
    @role_required(Role.ADMIN)
    def admin_update_user(user_id: int):
        user = db.session.get(User, user_id) or abort(404)
        form = AdminUserForm()

        if form.validate_on_submit():
            new_role = form.role.data

            # Запрет: админ не может менять свою роль
            if user.id == current_user.id and new_role != user.role:
                flash("Вы не можете изменить свою роль", "danger")
                return redirect(url_for("admin_panel"))

            # Запрет: нельзя назначать новых администраторов
            if new_role == Role.ADMIN and user.role != Role.ADMIN:
                flash("Назначение новых администраторов запрещено", "danger")
                return redirect(url_for("admin_panel"))

            old_role = user.role
            user.role = new_role

            # Сбрасываем пароль ТОЛЬКО если поле реально заполнено
            new_pw = (form.new_password.data or "").strip()
            if new_pw:
                user.set_password(new_pw)
                log_action(f"ADMIN_RESET_PASSWORD user_id={user.id}", current_user.id)

            user.set_phone(form.phone.data)
            db.session.commit()
            log_action(
                f"ADMIN_UPDATE_USER id={user.id}: role {old_role}->{user.role}",
                current_user.id
            )
            flash("Пользователь обновлён", "success")
        else:
            flash("Ошибка валидации: телефон должен быть только из цифр (10–15)", "danger")

        return redirect(url_for("admin_panel"))

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("base.html", error="403 — Доступ запрещён"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("base.html", error="404 — Не найдено"), 404