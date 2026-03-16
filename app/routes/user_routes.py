from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from app.forms import RegistrationForm, LoginForm
from app.models import User
from app import db

user_bp = Blueprint("user", __name__, url_prefix="/user")


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = RegistrationForm()
    if form.validate_on_submit():
        # 檢查帳號或 Email 是否已存在
        existing_user = User.query.filter(
            (User.email == form.email.data) | (User.username == form.username.data)
        ).first()
        if existing_user:
            flash("此 Email 或帳號已經被註冊過囉！", "warning")
            return redirect(url_for("user.register"))

        new_user = User(
            username=form.username.data,
            email=form.email.data,
        )
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()

        flash("註冊成功！請登入", "success")
        return redirect(url_for("user.login"))

    return render_template("register.html", form=form)


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f"歡迎回來，{user.username}！", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.home"))
        else:
            flash("Email 或密碼錯誤！", "danger")

    return render_template("login.html", form=form)


@user_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("你已成功登出", "info")
    return redirect(url_for("main.home"))
