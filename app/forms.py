from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length


# ------------------------------
# 登入表單（用 Email 登入）
# ------------------------------
class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email(), Length(1, 120)])
    password = PasswordField("密碼", validators=[DataRequired(), Length(6, 128)])
    submit = SubmitField("登入")


# ------------------------------
# 註冊表單
# ------------------------------
class RegistrationForm(FlaskForm):
    username = StringField("帳號", validators=[DataRequired(), Length(1, 50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("密碼", validators=[DataRequired(), Length(6, 128)])
    submit = SubmitField("註冊")


# 如果你原本有用 RegisterForm 這個名字，這行可以保留相容性
RegisterForm = RegistrationForm


# ------------------------------
# 心情輸入表單（現在實際是用 HTML form，不一定要用到）
# ------------------------------
class MoodForm(FlaskForm):
    mood = SelectField("今天心情", choices=[], validators=[DataRequired()])
    note = TextAreaField("想記錄的內容")
    submit = SubmitField("提交")
