import io
import base64
from typing import Dict, List, Optional

import matplotlib
matplotlib.use("Agg")  # 使用非 GUI backend，避免在 Flask 下出現 Tkinter 警告
import matplotlib.pyplot as plt


# 一次設定全域中文字型（讓圖表能正常顯示中文）
plt.rcParams["font.sans-serif"] = [
    "Microsoft JhengHei",   # Windows 常見：微軟正黑體
    "Noto Sans CJK TC",     # Noto 中文
    "PMingLiU",             # 新細明體
    "SimHei",               # 黑體（部分環境）
]
plt.rcParams["axes.unicode_minus"] = False  # 正確顯示負號


LEVEL_TO_NUM = {"輕度": 1, "中度": 2, "重度": 3}


def _fig_to_base64() -> str:
    """把目前的 Matplotlib 圖轉成 Base64 字串，方便在 <img> 直接顯示。"""
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")
    buf.close()
    plt.close()
    return img_b64


def plot_mood_trend(mood_history: List[Dict]) -> Optional[str]:
    """
    繪製「心情強度趨勢折線圖」。
    mood_history: [{'date': '2025-11-01', 'level': '輕度', ...}, ...]
    """
    if not mood_history:
        return None

    dates = [item.get("date", "") for item in mood_history]
    levels_str = [item.get("level", "中度") for item in mood_history]
    levels_num = [LEVEL_TO_NUM.get(l, 2) for l in levels_str]

    plt.figure(figsize=(8, 4))
    plt.plot(dates, levels_num, marker="o")

    plt.yticks([1, 2, 3], ["輕度", "中度", "重度"])
    plt.xlabel("日期")
    plt.ylabel("心情強度")
    plt.title("心情強度趨勢")
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)

    return _fig_to_base64()


def plot_mood_counts_bar(mood_counts: Dict[str, int]) -> Optional[str]:
    """
    繪製「各心情出現次數長條圖」。
    mood_counts: {'開心': 3, '難過': 2, ...}
    """
    if not mood_counts:
        return None

    labels = list(mood_counts.keys())
    values = list(mood_counts.values())

    plt.figure(figsize=(8, 4))
    plt.bar(labels, values)
    plt.xlabel("心情")
    plt.ylabel("次數")
    plt.title("各心情出現次數")
    plt.xticks(rotation=45)

    return _fig_to_base64()


def plot_level_distribution_bar(level_counts: Dict[str, int]) -> Optional[str]:
    """
    繪製「心情強度分布長條圖」。
    level_counts: {'輕度': 5, '中度': 3, '重度': 1}
    """
    if not level_counts:
        return None

    # 按照既定順序顯示
    labels = ["輕度", "中度", "重度"]
    values = [level_counts.get(l, 0) for l in labels]

    plt.figure(figsize=(6, 4))
    plt.bar(labels, values)
    plt.xlabel("強度")
    plt.ylabel("次數")
    plt.title("心情強度分布")

    return _fig_to_base64()


def plot_mood_pie(mood_counts: Dict[str, int]) -> Optional[str]:
    """
    繪製「各心情比例圓餅圖」。
    mood_counts: {'開心': 3, '難過': 2, ...}
    """
    if not mood_counts:
        return None

    labels = list(mood_counts.keys())
    sizes = list(mood_counts.values())

    plt.figure(figsize=(5.5, 5.5))
    plt.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        startangle=140,
        textprops={"fontsize": 10},
    )
    plt.title("心情分布比例")

    return _fig_to_base64()
