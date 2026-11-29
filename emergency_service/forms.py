from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Regexp


class RegisterForm(FlaskForm):
    username = StringField("Логин",
                           validators=[DataRequired(), Length(3, 50, message="Логин должен быть от 3 до 50 символов")])

    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введите email"),
            Email(message="Некорректный формат email. Пример: user@mail.ru"),
            Regexp(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
                   message="Email должен содержать @ и доменную зону (например, .ru, .com)")
        ]
    )

    phone = StringField(
        "Телефон",
        validators=[
            DataRequired(message="Введите телефон"),
            Regexp(
                regex=r'^[\d\s\+\-\(\)]{10,18}$',
                message="Телефон должен содержать только цифры, пробелы, +, -, скобки и быть от 10 до 18 символов"
            )
        ]
    )

    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Введите пароль"),
            Length(min=8, max=64, message="Пароль должен содержать минимум 8 символов!"),
            Regexp(
                regex=r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{8,}$',
                message="Пароль должен содержать хотя бы одну букву и одну цифру!"
            )
        ]
    )
    confirm = PasswordField("Повтор пароля",
                            validators=[DataRequired(), EqualTo("password", message="Пароли не совпадают")])


class LoginForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired()])
    password = PasswordField("Пароль", validators=[DataRequired()])


class CallForm(FlaskForm):
    description = TextAreaField("Описание", validators=[DataRequired(), Length(5, 1000)])
    location = StringField("Адрес / Координаты", validators=[DataRequired()])
    priority = SelectField("Приоритет", choices=[("normal", "Обычный"), ("urgent", "Срочный")], default="normal")


class StatusForm(FlaskForm):
    status = SelectField("Статус",
                         choices=[("pending", "Ожидает"), ("en_route", "Бригада в пути"), ("arrived", "На месте"),
                                  ("closed", "Закрыт")])