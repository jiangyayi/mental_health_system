import random
import re
from typing import Optional

from app.mood_data import moods


# -------------------------------
# 1. 類別與關鍵字定義
# -------------------------------

NEGATIVE_MOODS = [
    "焦慮", "壓力大", "壓力", "悲傷", "難過", "心煩", "憤怒", "生氣",
    "無助", "恐懼", "害怕", "失望", "自責", "孤單", "放棄",
    "疲倦", "疲憊", "沮喪", "低落", "憂鬱", "崩潰",
]

# 比較像「低能量 / 無精打采」的情緒
LOW_ENERGY_MOODS = [
    "無聊", "懶散", "放空", "疲倦", "疲憊",
]

POSITIVE_MOODS = [
    "快樂", "開心", "幸福", "感恩", "放鬆", "安心", "期待",
    "興奮", "滿足", "感動", "驕傲",
]

# 非常嚴重的風險字眼：只要出現就直接當「重度」
VERY_STRONG_RISK_WORDS = [
    "不想活", "活不下去", "想死", "想自殺", "自殺", "結束生命",
    "傷害自己", "割腕", "想消失", "消失算了", "不存在比較好",
]

# 強烈負向情緒描述：通常是中重度
STRONG_NEGATIVE_WORDS = [
    "快崩潰", "要崩潰", "崩潰中", "受不了", "撐不住",
    "好痛苦", "超痛苦", "真的很痛苦",
    "好難受", "好難過", "難受死了", "煎熬",
    "完全不想動", "什麼都不想做",
]

# 輕中度負向描述：煩、累、悶、無聊…
MILD_NEGATIVE_WORDS = [
    "有點煩", "小煩", "煩躁", "心情不好",
    "無聊", "很無聊", "有點無聊", "悶悶的", "悶",
    "有點難過", "有點憂鬱", "有點焦慮",
    "有點累", "好累", "累死了",
    "壓力有點大", "壓力好大",
]

# 語氣加強字眼
STRONG_INTENSIFIERS = ["超級", "非常", "爆炸", "爆", "真的很"]
WEAK_INTENSIFIERS = ["很", "蠻", "滿", "有點", "有一點"]

# 有在自我調適 / 緩和的字眼
COPING_WORDS = [
    "還好", "沒事", "可以接受", "習慣了", "慢慢好一點",
    "感覺好一些", "好很多", "但我覺得還可以", "撐得住",
    "慢慢調整", "試著調適中", "試著放下", "有在調整",
]

# 笑聲 / 自我調侃 / 正向表情
LAUGH_TOKENS = [
    "哈哈", "哈哈", "呵呵", "XD", "xdd", "xD", "QQ（開玩笑用）",
    "😂", "🤣", "😆", "😄",
]


# -------------------------------
# 2. 短句特別規則
# -------------------------------

def _short_text_rule(text: str) -> Optional[str]:
    """
    專門給「超短句」的判斷規則：
    例如：「很無聊」「有點煩」「好累」「心情不好」等等。

    這邊的目標是：
    - 避免「放空 + 很無聊」就被判成重度。
    - 但若短句中出現極端字眼（例如「想死」），仍要視為重度。
    """
    text = text.strip()
    length = len(text)

    if length == 0:
        return None

    # 超短：<= 6 個字，通常只是一句簡單描述
    if length <= 6:
        # 先看是否有非常嚴重的字眼
        if any(kw in text for kw in VERY_STRONG_RISK_WORDS):
            return "重度"

        # 有非常強烈負面字眼 → 至少中度
        if any(kw in text for kw in STRONG_NEGATIVE_WORDS):
            return "中度"

        # 一般輕中度負向字眼 → 多數視為「輕度」
        if any(kw in text for kw in MILD_NEGATIVE_WORDS):
            return "輕度"

        # 如果是類似「好難過」「超痛苦」但沒有太多內容 → 中度
        if ("難過" in text) or ("痛苦" in text) or ("崩潰" in text):
            return "中度"

        # 如果句子看起來是正向（超開心、好幸福…）
        if any(p in text for p in POSITIVE_MOODS):
            if any(kw in text for kw in STRONG_INTENSIFIERS + WEAK_INTENSIFIERS):
                return "中度"  # 強烈正向 → 中度快樂
            return "輕度"

        # 其他很短的描述，預設輕度
        return "輕度"

    return None


# -------------------------------
# 3. 綜合評分規則
# -------------------------------

def _estimate_level(selected_mood: Optional[str], user_input: Optional[str]) -> str:
    """
    根據「情緒種類 + 文字內容（語意特徵）」估計強度。
    回傳：'輕度' / '中度' / '重度'
    """
    text = (user_input or "").strip()

    # 0. 先檢查「極高風險」字眼（即使很短，也直接重度）
    if any(kw in text for kw in VERY_STRONG_RISK_WORDS):
        return "重度"

    # 1. 若是超短句，先用短句規則處理
    if text:
        short_result = _short_text_rule(text)
        if short_result is not None:
            return short_result

    # 2. 開始綜合評分
    score = 1.0  # 1 = 輕度起跳

    # 情緒本身是否偏負向 / 低能量
    if selected_mood in NEGATIVE_MOODS:
        score += 1.0
    elif selected_mood in LOW_ENERGY_MOODS:
        score += 0.5
    else:
        # 正向 / 中性情緒，基礎分數保持 1
        score += 0.0

    # 負向字眼的分數
    neg_score = 0.0
    if any(kw in text for kw in STRONG_NEGATIVE_WORDS):
        neg_score += 2.0
    if any(kw in text for kw in MILD_NEGATIVE_WORDS):
        neg_score += 0.8

    # 語氣強度（只有在有負向內容或負向情緒時才加強）
    intensity = 0.0
    has_negative_context = (neg_score > 0) or (selected_mood in NEGATIVE_MOODS) or any(
        word in text for word in ["煩", "累", "不想", "懶得", "悶"]
    )
    if has_negative_context:
        if any(kw in text for kw in STRONG_INTENSIFIERS):
            intensity += 1.0
        if any(kw in text for kw in WEAK_INTENSIFIERS):
            intensity += 0.5

    # 文字長度（只在有負向內容時考慮）
    length_score = 0.0
    length = len(text)
    if has_negative_context:
        if length > 40:
            length_score += 0.5
        if length > 80:
            length_score += 0.5
        if length > 150:
            length_score += 0.5

    # 調適字眼：稍微往下拉一點分數
    coping_offset = 0.0
    if any(kw in text for kw in COPING_WORDS):
        coping_offset -= 0.7

    # 若文字中有很多「！」或「？」 → 情緒較激動
    exclamations = len(re.findall(r"[!！]+", text))
    questions = len(re.findall(r"[?？]+", text))
    punctuation_boost = 0.0
    if exclamations >= 2:
        punctuation_boost += 0.5
    if questions >= 3:
        punctuation_boost += 0.3

    # 若有笑聲 / 表情符號，代表仍有一些正向 / 自我調侃 → 稍微減分
    laugh_offset = 0.0
    if any(token in text for token in LAUGH_TOKENS):
        laugh_offset -= 0.5

    # 將各項分數加總
    score += neg_score
    score += intensity
    score += length_score
    score += coping_offset
    score += punctuation_boost
    score += laugh_offset

    # 特別處理「無聊 / 放空 / 懶散」：
    # 如果內容很短、沒有嚴重字眼，多半只是輕度或中度。
    if (selected_mood in LOW_ENERGY_MOODS) or ("無聊" in text) or ("放空" in text):
        if length < 30 and not any(kw in text for kw in STRONG_NEGATIVE_WORDS + VERY_STRONG_RISK_WORDS):
            score = min(score, 1.8)  # 最多中度邊緣

    # 若完全沒偵測到負向字眼、又不是負向情緒：
    # 多半是正向 / 中性，最多到中度。
    if neg_score == 0 and (selected_mood not in NEGATIVE_MOODS):
        score = min(score, 2.0)

    # 限制在 1～3 區間
    score = max(1.0, min(3.0, score))

    # 映射成標籤
    if score < 1.6:
        return "輕度"
    elif score < 2.4:
        return "中度"
    else:
        return "重度"


# -------------------------------
# 4. 對外主函式
# -------------------------------

def analyze_mood(
    user_input: Optional[str] = None,
    selected_mood: Optional[str] = None,
):
    """
    分析使用者心情：
    - user_input: 使用者文字輸入（可選）
    - selected_mood: 使用者從下拉選單選的心情

    回傳: mood(心情字串), level(輕/中/重), suggestions(建議 list，已隨機抽樣)
    """
    # 1) 確定要用哪個心情 key
    if selected_mood and selected_mood in moods:
        mood = selected_mood
    else:
        mood = random.choice(list(moods.keys()))

    # 2) 用「心情種類 + 文字內容」估計強度
    level = _estimate_level(selected_mood or mood, user_input)

    # 3) 取該心情 + 強度對應的建議
    mood_dict = moods.get(mood, {})
    if level in mood_dict:
        raw_suggestions = mood_dict[level]
    elif "中度" in mood_dict:
        raw_suggestions = mood_dict["中度"]
    elif "輕度" in mood_dict:
        raw_suggestions = mood_dict["輕度"]
    else:
        raw_suggestions = ["試著先照顧好自己，必要時可以尋求專業協助。"]

    # 確保是 list
    if isinstance(raw_suggestions, (list, tuple)):
        candidates = list(raw_suggestions)
    else:
        candidates = [str(raw_suggestions)]

    # 隨機打亂，取 1～3 句，避免每次都同一組
    random.shuffle(candidates)
    k = min(len(candidates), 3)
    suggestions = candidates[:k]

    return mood, level, suggestions
