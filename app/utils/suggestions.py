from app.mood_data import moods


def get_suggestions(mood, level):
    """
    根據心情與強度回傳建議列表
    - mood: 使用者心情 (string)
    - level: 強度，"輕度" / "中度" / "重度" (string)

    回傳: 建議列表
    """
    if mood not in moods:
        raise ValueError(f"心情 '{mood}' 不存在於資料庫")

    if level not in ["輕度", "中度", "重度"]:
        raise ValueError(f"強度 '{level}' 不正確，必須是 輕度 / 中度 / 重度")

    return moods[mood][level]
