from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class RegisterForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired(), Length(3, 50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Телефон", validators=[DataRequired(), Length(10, 20)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6, max=64)])
    confirm = PasswordField("Повтор пароля", validators=[DataRequired(), EqualTo("password")])

class LoginForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired()])
    password = PasswordField("Пароль", validators=[DataRequired()])

class CallForm(FlaskForm):
    description = TextAreaField("Описание", validators=[DataRequired(), Length(5, 1000)])
    location = StringField("Адрес / Координаты", validators=[DataRequired()])
    priority = SelectField("Приоритет", choices=[("normal", "Обычный"), ("urgent", "Срочный")], default="normal")

class StatusForm(FlaskForm):
    status = SelectField("Статус", choices=[("pending", "Ожидает"), ("en_route", "Бригада в пути"), ("arrived", "На месте"), ("closed", "Закрыт")])