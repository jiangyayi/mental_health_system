from flask import Blueprint, redirect, url_for
from flask_login import login_required, logout_user

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # 統一轉到 user blueprint 的登入
    return redirect(url_for("user.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # 統一轉到 user blueprint 的註冊
    return redirect(url_for("user.register"))


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.home"))
