# app/moods.py
from collections import defaultdict
from datetime import timedelta
import statistics as stats_mod

from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    Response,
)
from flask_login import login_required, current_user

from app import db
from app.models import MoodRecord
from app.utils.mood_analysis import analyze_mood
from app.utils.visualization import (
    plot_mood_trend,
    plot_mood_counts_bar,
    plot_level_distribution_bar,
    plot_mood_pie,
)
from app.mood_data import moods, PUBLIC_MOOD_KEYS  # 🔹 這裡不再 import JOKES

mood_bp = Blueprint("mood", __name__, url_prefix="/mood")

# ------------------------------------------------
# 在這裡「內建」一份笑話清單，不靠 mood_data.JOKES
# ------------------------------------------------
JOKES = [
    "昨天心情不好去跑步，結果跑兩步就更不好了，因為好喘。",
    "老師問：『為什麼遲到？』我說：『因為鐘聲響了我才知道要快。』",
    "手機最怕什麼？沒電？錯，是被沒收。",
    "有人說笑一笑十年少，那我應該已經變回幼稚園了。",
    "作業最可怕的地方是什麼？是它昨天就該寫完。",
    "每天早上起床都在想：鬧鐘是不是我的宿敵。",
    "我不是不運動，我只是在蓄力，一蓄就蓄了一整年。",
    "成績單就像鬼故事，不想看又忍不住一直想起來。",
    "明明很想早睡，但手機說：再滑五分鐘就好。",
    "我最擅長的一句英文：Sorry, I don’t know.",
    "有人說睡前不要玩手機，結果我只好改成邊睡邊玩。",
    "今天最有成就感的事，就是成功按下了『稍後提醒』。",
    "如果打開書本也有抽卡特效，我應該早就成為學霸了。",
    "減肥計畫 Day 1：先吃飽，明天再開始。",
    "老師說，考不好只是暫時的。我覺得我暫時得有點久。",
    "我不是沒動力，我只是在等宇宙給我一個理由。",
    "假日最可怕的一句話：等一下要開學了。",
    "我以為長大會變輕鬆，結果只是作業變成報告、考試變成會議。",
    "如果煩惱可以換成點數，我應該已經可以抽到傳說角色了。",
    "笑一笑不一定變好，但至少比哭比較省水。",
]


# -----------------------------
# 1. 新增 / 填寫心情（日記本 + 分析）
# -----------------------------
@mood_bp.route("/", methods=["GET", "POST"])
@login_required
def add_mood():
    if request.method == "POST":
        selected_mood = request.form.get("mood") or ""
        note = request.form.get("note") or ""
        is_anonymous = bool(request.form.get("is_anonymous"))

        # 分析心情 (情緒＋文字 → level＋建議)
        mood, level, suggestions = analyze_mood(
            user_input=note,
            selected_mood=selected_mood,
        )

        # 把前 3 條建議串成一段文字
        advice_text = "；".join(suggestions[:3])

        record = MoodRecord(
            user_id=current_user.id,
            mood=mood,
            note=note,
            advice=advice_text,
            created_at=datetime.utcnow(),
            is_anonymous=is_anonymous,
        )
        db.session.add(record)
        db.session.commit()

        # 小任務：依強度給幾個簡單的行動
        if level == "輕度":
            tasks = [
                "今天找一件你覺得還不錯的小事，認真記錄下來。",
                "睡前花 3 分鐘做深呼吸，讓明天有個好開始。",
            ]
        elif level == "中度":
            tasks = [
                "選一個你信任的人，傳一則訊息聊聊今天的感受。",
                "幫自己安排一個 10 分鐘的小休息，只做讓自己放鬆的事。",
            ]
        else:  # 重度
            tasks = [
                "列出 1–2 個可以求助的人或管道，如果覺得可以，嘗試聯絡其中一位。",
                "今天先允許自己「不用那麼完美」，把最重要的一件事情完成就好。",
            ]

        return render_template(
            "analysis.html",
            mood=mood,
            level=level,
            note=note,
            advice=advice_text,
            tasks=tasks,
            trend_img=None,  # 詳細圖表在 /mood/stats
        )

    # GET：顯示填寫頁（只有 PUBLIC_MOOD_KEYS）
    return render_template("mood.html", moods=PUBLIC_MOOD_KEYS)


# -----------------------------
# 2. 歷史紀錄（對應 url_for('mood.list_moods')）
# -----------------------------
@mood_bp.route("/history")
@login_required
def list_moods():
    records = (
        MoodRecord.query.filter_by(user_id=current_user.id)
        .order_by(MoodRecord.created_at.desc())
        .all()
    )
    return render_template("mood_list.html", records=records)


# -----------------------------
# 3. 編輯心情紀錄
# -----------------------------
@mood_bp.route("/<int:record_id>/edit", methods=["GET", "POST"])
@login_required
def edit_mood(record_id: int):
    record = MoodRecord.query.get_or_404(record_id)
    if record.user_id != current_user.id:
        flash("你沒有權限編輯這筆紀錄。", "danger")
        return redirect(url_for("mood.list_moods"))

    if request.method == "POST":
        selected_mood = request.form.get("mood") or record.mood
        note = request.form.get("note") or ""
        is_anonymous = bool(request.form.get("is_anonymous"))

        mood, level, suggestions = analyze_mood(
            user_input=note,
            selected_mood=selected_mood,
        )
        advice_text = "；".join(suggestions[:3])

        record.mood = mood
        record.note = note
        record.advice = advice_text
        record.is_anonymous = is_anonymous
        db.session.commit()
        flash("已更新這筆心情紀錄。", "success")
        return redirect(url_for("mood.list_moods"))

    return render_template(
        "mood_edit.html",
        record=record,
        moods=PUBLIC_MOOD_KEYS,
    )


# -----------------------------
# 4. 刪除心情紀錄
# -----------------------------
@mood_bp.route("/<int:record_id>/delete", methods=["POST"])
@login_required
def delete_mood(record_id: int):
    record = MoodRecord.query.get_or_404(record_id)
    if record.user_id != current_user.id:
        flash("你沒有權限刪除這筆紀錄。", "danger")
        return redirect(url_for("mood.list_moods"))

    db.session.delete(record)
    db.session.commit()
    flash("已刪除心情紀錄。", "success")
    return redirect(url_for("mood.list_moods"))


# -----------------------------
# 5. 心情統計（折線圖 + 長條圖 + 強度分布 + 圓餅圖）
# -----------------------------
@mood_bp.route("/stats")
@login_required
def stats():
    records = (
        MoodRecord.query.filter_by(user_id=current_user.id)
        .order_by(MoodRecord.created_at.asc())
        .all()
    )

    if not records:
        return render_template("stats.html", has_data=False)

    mood_counts = {}
    level_counts = {"輕度": 0, "中度": 0, "重度": 0}
    mood_history = []

    # 進階統計用
    score_map = {"輕度": 1, "中度": 2, "重度": 3}
    weekday_scores = defaultdict(list)               # 每個星期幾的分數
    weekday_mood_counts = defaultdict(lambda: defaultdict(int))  # 每個星期幾的心情次數

    from app.utils.mood_analysis import analyze_mood

    for r in records:
        mood = r.mood
        mood_counts[mood] = mood_counts.get(mood, 0) + 1

        # 重新估一次強度（確保有 level）
        _, lvl, _ = analyze_mood(user_input=r.note, selected_mood=mood)
        if lvl in level_counts:
            level_counts[lvl] += 1

        created_date = r.created_at.date()
        mood_history.append(
            {
                "date": r.created_at.strftime("%Y-%m-%d"),
                "mood": mood,
                "level": lvl,
                "date_obj": created_date,
            }
        )

        # 星期分析
        wd = r.created_at.weekday()  # 0=週一,...,6=週日
        weekday_scores[wd].append(score_map.get(lvl, 1))
        weekday_mood_counts[wd][mood] += 1

    # ========= 圖表：折線、心情長條、強度長條、圓餅圖 =========
    trend_img = plot_mood_trend(mood_history)
    mood_bar_img = plot_mood_counts_bar(mood_counts)
    level_bar_img = plot_level_distribution_bar(level_counts)
    mood_pie_img = plot_mood_pie(mood_counts)

    # ========= 基本摘要統計 =========
    total_records = len(records)
    total_days = len({r.created_at.date() for r in records})
    top_mood = max(mood_counts.items(), key=lambda x: x[1])[0] if mood_counts else None
    top_level = max(level_counts.items(), key=lambda x: x[1])[0] if level_counts else None

    # 最近 7 筆紀錄的平均強度（大約偏輕 / 中 / 重）
    recent_avg_level = None
    if mood_history:
        recent = mood_history[-7:]
        if recent:
            avg_score = sum(score_map.get(x["level"], 1) for x in recent) / len(recent)
            if avg_score < 1.5:
                recent_avg_level = "偏輕度"
            elif avg_score < 2.5:
                recent_avg_level = "大約中度"
            else:
                recent_avg_level = "偏重度"

    # ========= 情緒波動指數（全部紀錄的標準差） =========
    level_scores = [score_map.get(x["level"], 1) for x in mood_history]
    if len(level_scores) >= 2:
        vol = stats_mod.pstdev(level_scores)
    else:
        vol = 0.0

    if vol < 0.25:
        volatility_label = "非常穩定"
    elif vol < 0.6:
        volatility_label = "略有起伏"
    else:
        volatility_label = "波動較大"

    volatility_score = round(vol, 2)

    # ========= 連續記錄天數（目前連續 / 歷史最長） =========
    unique_dates = sorted({x["date_obj"] for x in mood_history})
    if not unique_dates:
        streak_current = 0
        streak_longest = 0
    else:
        streak_longest = 1
        streak_current = 1
        for i in range(1, len(unique_dates)):
            if unique_dates[i] == unique_dates[i - 1] + timedelta(days=1):
                streak_current += 1
            else:
                streak_current = 1
            if streak_current > streak_longest:
                streak_longest = streak_current

    # ========= 星期心情概覽（哪一天最常快樂 / 最累） =========
    weekday_names = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    weekday_summary = []

    for wd in range(7):
        scores = weekday_scores.get(wd)
        if not scores:
            continue
        avg = sum(scores) / len(scores)
        if avg < 1.5:
            avg_label = "偏輕度"
        elif avg < 2.5:
            avg_label = "大約中度"
        else:
            avg_label = "偏重度"

        mood_dict = weekday_mood_counts.get(wd, {})
        top_mood_wd = (
            max(mood_dict.items(), key=lambda x: x[1])[0]
            if mood_dict
            else None
        )

        weekday_summary.append(
            {
                "weekday": weekday_names[wd],
                "avg_level_label": avg_label,
                "avg_score": round(avg, 2),
                "top_mood": top_mood_wd,
                "count": len(scores),
            }
        )

    return render_template(
        "stats.html",
        has_data=True,
        trend_img=trend_img,
        mood_bar_img=mood_bar_img,
        level_bar_img=level_bar_img,
        mood_pie_img=mood_pie_img,
        mood_counts=mood_counts,
        level_counts=level_counts,
        # 基本統計
        total_records=total_records,
        total_days=total_days,
        top_mood=top_mood,
        top_level=top_level,
        recent_avg_level=recent_avg_level,
        # 進階統計
        volatility_score=volatility_score,
        volatility_label=volatility_label,
        streak_current=streak_current,
        streak_longest=streak_longest,
        weekday_summary=weekday_summary,
    )

# -----------------------------
# 6. 呼吸練習頁面
# -----------------------------
@mood_bp.route("/breath")
@login_required
def breath():
    return render_template("breath.html")


# -----------------------------
# 7. 安定工具箱頁面
# -----------------------------
@mood_bp.route("/toolbox")
@login_required
def toolbox():
    return render_template("toolbox.html")


# -----------------------------
# 8. 笑話 API（按「再來一輪」的來源）
# -----------------------------
@mood_bp.route("/joke")
@login_required
def joke():
    import random

    if not JOKES:
        return jsonify({"joke": "目前笑話庫是空的，可以之後再補充更多內容。"})
    return jsonify({"joke": random.choice(JOKES)})


# -----------------------------
# 9. 真人輔導頁面
# -----------------------------
@mood_bp.route("/counseling")
@login_required
def counseling():
    counselors = [
        {
            "name": "王小明 老師",
            "title": "諮商心理師",
            "phone": "02-1234-5678",
            "email": "counselor_wang@example.com",
            "line": "@counselor_wang",
            "expertise": ["學業壓力", "人際關係", "情緒調適"],
            "note": "適合想談談學校生活壓力、同儕相處、情緒起伏的學生。",
        },
        {
            "name": "林小美 老師",
            "title": "臨床心理師",
            "phone": "02-9876-5432",
            "email": "counselor_lin@example.com",
            "line": "@counselor_lin",
            "expertise": ["焦慮情緒", "自我認同", "家庭議題"],
            "note": "如果你常常焦慮、睡不好，或對自己有很多擔心，可以優先考慮這位老師。",
        },
    ]
    return render_template("counseling.html", counselors=counselors)


# -----------------------------
# 10. 匯出 CSV
# -----------------------------
@mood_bp.route("/export")
@login_required
def export_csv():
    import csv
    from io import StringIO

    records = (
        MoodRecord.query.filter_by(user_id=current_user.id)
        .order_by(MoodRecord.created_at.asc())
        .all()
    )

    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(["日期時間", "心情", "內容", "建議", "是否匿名"])

    for r in records:
        cw.writerow(
            [
                r.created_at.strftime("%Y-%m-%d %H:%M"),
                r.mood,
                (r.note or "").replace("\n", " "),
                (r.advice or "").replace("\n", " "),
                "是" if getattr(r, "is_anonymous", False) else "否",
            ]
        )

    output = si.getvalue().encode("utf-8-sig")
    return Response(
        output,
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=mood_records.csv"
        },
    )
