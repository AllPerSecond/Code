from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Regexp


class RegisterForm(FlaskForm):
    username = StringField("Логин", validators=[
        DataRequired(message="Введите логин"),
        Length(3, 50, message="Логин должен быть от 3 до 50 символов")
    ])

    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введите email"),
            Email(message="Некорректный формат email. Пример: user@mail.ru"),
            Regexp(
                r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
                message="Email должен содержать @ и доменную зону"
            )
        ]
    )

    phone = StringField(
        "Телефон",
        validators=[
            DataRequired(message="Введите телефон"),
            Regexp(
                r'^(\+7|8|7)[\s\-]?\(?9\d{2}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}$',
                message="Введите корректный номер: +79001112233, 79001112233 или 89001112233"
            )
        ]
    )

    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Введите пароль"),
            Length(min=8, max=64, message="Пароль должен содержать минимум 8 символов"),
            Regexp(
                r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{8,}$',
                message="Пароль должен содержать хотя бы одну букву и одну цифру"
            )
        ]
    )

    confirm = PasswordField("Повтор пароля", validators=[
        DataRequired(message="Повторите пароль"),
        EqualTo("password", message="Пароли не совпадают")
    ])


class LoginForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired(message="Введите логин")])
    password = PasswordField("Пароль", validators=[DataRequired(message="Введите пароль")])


class CallForm(FlaskForm):
    description = TextAreaField("Описание", validators=[
        DataRequired(message="Введите описание"),
        Length(5, 1000, message="Описание должно быть от 5 до 1000 символов")
    ])
    location = StringField("Адрес / Координаты", validators=[DataRequired(message="Введите адрес")])
    priority = SelectField(
        "Приоритет",
        choices=[("normal", "Обычный"), ("urgent", "Срочный")],
        default="normal"
    )


class StatusForm(FlaskForm):
    status = SelectField(
        "Статус",
        choices=[
            ("pending", "Ожидает"),
            ("en_route", "Бригада в пути"),
            ("arrived", "На месте"),
            ("closed", "Закрыт")
        ]
    )


class AdminUserForm(FlaskForm):
    role = SelectField(
        "Роль",
        choices=[
            ("client", "Клиент"),
            ("employee", "Сотрудник"),
            ("admin", "Администратор")
        ]
    )

    new_password = PasswordField(
        "Новый пароль (если нужно сбросить)",
        validators=[Length(max=64, message="Пароль не должен превышать 64 символа")]
    )

    phone = StringField(
        "Телефон",
        validators=[
            DataRequired(message="Введите телефон"),
            Regexp(
                r'^(\+7|8|7)[\s\-]?\(?9\d{2}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}$',
                message="Введите корректный номер: +79001112233, 79001112233 или 89001112233"
            )
        ]
    )