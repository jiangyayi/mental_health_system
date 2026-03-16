import os

# 專案根目錄位置（給 SQLite 用，比較穩）
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    # 先從環境變數抓 SECRET_KEY，沒有的話用預設值（開發用）
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev_secret_key"

    # 決定要用哪一種資料庫：sqlite 或 mysql
    DB_ENGINE = os.environ.get("DB_ENGINE", "sqlite").lower()

    if DB_ENGINE == "mysql":
        # MySQL 相關設定，可由環境變數覆蓋
        DB_USER = os.environ.get("DB_USER", "mood_user")
        DB_PASSWORD = os.environ.get("DB_PASSWORD", "mood_password")
        DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
        DB_NAME = os.environ.get("DB_NAME", "mood_app")

        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
        )
    else:
        # 預設用 SQLite 本地檔案，放在專案目錄下
        SQLALCHEMY_DATABASE_URI = (
            "sqlite:///" + os.path.join(basedir, "site.db")
        )

    # 關掉不必要的事件追蹤，省資源
    SQLALCHEMY_TRACK_MODIFICATIONS = False

