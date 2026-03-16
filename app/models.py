from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db, login_manager


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    # 直接存加密後的密碼字串
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    moods = db.relationship("MoodRecord", backref="user", lazy=True)

    def set_password(self, password: str) -> None:
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password, password)

    def __repr__(self) -> str:
        return f"<User {self.username}>"


class MoodRecord(db.Model):
    __tablename__ = "mood_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )
    mood = db.Column(db.String(50), nullable=False)
    note = db.Column(db.Text, nullable=True)
    advice = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 之後如果有需要「真正匿名」給老師看／報表，可以用這個欄位
    is_anonymous = db.Column(db.Boolean, default=False)

    def __repr__(self) -> str:
        return f"<MoodRecord mood={self.mood} user={self.user_id}>"


@login_manager.user_loader
def load_user(user_id: str):
    return User.query.get(int(user_id))
