# mental_health_system/run.py

from app import create_app, db
from app.models import User, MoodRecord

app = create_app()


def create_sample_data():
    """初始化測試資料，只會執行一次"""
    # 如果已經有使用者，就不要重複建立
    if User.query.first():
        return

    # 建一個測試用帳號
    user1 = User(username="testuser", email="test@test.com")
    user1.set_password("123456")
    db.session.add(user1)
    db.session.commit()

    # 建幾筆簡單的心情紀錄（不放 level，讓系統自己算）
    sample_moods = [
        MoodRecord(user_id=user1.id, mood="快樂", note="今天跟同學一起吃飯，覺得蠻放鬆的。"),
        MoodRecord(user_id=user1.id, mood="焦慮", note="下週要期中考，還是有點擔心會準備不夠。"),
        MoodRecord(user_id=user1.id, mood="無奈", note="報告分組遇到雷隊友，只能盡量調整心態。"),
    ]

    db.session.add_all(sample_moods)
    db.session.commit()

    print("✔ 已新增測試使用者與心情資料！（帳號：testuser / 密碼：123456）")


# 啟動前先確保資料表存在，並建立測試資料
with app.app_context():
    db.create_all()
    create_sample_data()

if __name__ == "__main__":
    app.run(debug=True)
