// =========================
// 1. 每日提醒：今天還沒寫心情
// =========================
document.addEventListener("DOMContentLoaded", function () {
    const reminder = document.getElementById("daily-reminder");
    if (!reminder) return;

    try {
        const today = new Date().toISOString().slice(0, 10);
        const lastDate = localStorage.getItem("last_mood_date");

        if (lastDate !== today) {
            reminder.style.display = "block";
        }
    } catch (e) {
        // 如果瀏覽器不支援 localStorage，就安靜忽略
    }
});

// =========================
// 2. 隨機笑話：再來一輪
// =========================
const JOKES = [
    "今天不必完美，正常發呆就很棒了。",
    "如果作業會說話，它大概也不想被寫。",
    "人生就像考卷，不會的先跳過，去吃東西。",
    "你不是拖延，你只是在思考最佳出手時機。",
    "心情不好可以喝水，至少你的細胞會很開心。",
    "老師點名叫到你，那是一種宇宙關注。",
    "如果覺得自己很廢，至少你還會呼吸，這很重要。",
    "期中考只是宇宙的小考驗，真正的考驗是早八。",
    "覺得撐不下去的時候，看看床，它一直等你。",
    "你不是睡過頭，只是在和現實保持安全距離。",
    "世界那麼吵，你願意來寫日記，是一種勇氣。",
    "今天如果只完成一件事，活著就算過關。",
    "心情像沒充電的手機，那就先當飛航模式。",
    "覺得自己很普通？普通人也可以過得很舒服。",
    "做不到全部沒關係，做到一點點也很值得。",
    "考試會過去，梗圖會留下來。",
    "別太苛責自己，你已經在努力撐住今天了。",
    "有時候放空不是浪費時間，是腦袋在重開機。",
    "你是限量版，不用跟別人的版本比較。",
    "就算一整天都在耍廢，你也在恢復能量。"
];

function renderRandomJokes() {
    const ul = document.getElementById("joke-list");
    if (!ul) return;

    ul.innerHTML = "";

    // 隨機抽 3 則不重複
    const available = [...JOKES];
    const selected = [];
    const count = Math.min(3, available.length);

    for (let i = 0; i < count; i++) {
        const idx = Math.floor(Math.random() * available.length);
        selected.push(available[idx]);
        available.splice(idx, 1);
    }

    selected.forEach((j) => {
        const li = document.createElement("li");
        li.textContent = j;
        ul.appendChild(li);
    });
}

document.addEventListener("DOMContentLoaded", function () {
    const jokeList = document.getElementById("joke-list");
    const jokeBtn = document.getElementById("joke-refresh-btn");

    if (jokeList && jokeBtn) {
        renderRandomJokes();
        jokeBtn.addEventListener("click", function () {
            renderRandomJokes();
        });
    }
});

// =========================
// 3. 安定工具箱：自己存放放鬆小招
// =========================
function loadTools() {
    try {
        const raw = localStorage.getItem("calm_tools");
        if (!raw) return [];
        return JSON.parse(raw);
    } catch (e) {
        return [];
    }
}

function saveTools(list) {
    try {
        localStorage.setItem("calm_tools", JSON.stringify(list));
    } catch (e) {
        // ignore
    }
}

function renderTools() {
    const listEl = document.getElementById("tool-list");
    if (!listEl) return;

    const tools = loadTools();
    listEl.innerHTML = "";

    if (tools.length === 0) {
        const li = document.createElement("li");
        li.className = "tool-empty";
        li.textContent = "目前還沒有工具，可以先加一個像「聽一首喜歡的歌」。";
        listEl.appendChild(li);
        return;
    }

    tools.forEach((t, index) => {
        const li = document.createElement("li");
        li.className = "tool-item";

        const span = document.createElement("span");
        span.textContent = t;

        const btn = document.createElement("button");
        btn.className = "tool-delete-btn";
        btn.textContent = "刪除";
        btn.addEventListener("click", function () {
            const updated = loadTools().filter((_, i) => i !== index);
            saveTools(updated);
            renderTools();
        });

        li.appendChild(span);
        li.appendChild(btn);
        listEl.appendChild(li);
    });
}

document.addEventListener("DOMContentLoaded", function () {
    const input = document.getElementById("tool-input");
    const addBtn = document.getElementById("tool-add-btn");
    const randomBtn = document.getElementById("tool-random-btn");
    const result = document.getElementById("tool-random-result");

    if (!input || !addBtn || !randomBtn || !result) {
        return;
    }

    renderTools();

    addBtn.addEventListener("click", function () {
        const text = input.value.trim();
        if (!text) return;

        const tools = loadTools();
        tools.push(text);
        saveTools(tools);
        input.value = "";
        renderTools();
    });

    randomBtn.addEventListener("click", function () {
        const tools = loadTools();
        if (tools.length === 0) {
            result.textContent = "還沒有工具可以抽，可以先新增一個喔。";
            return;
        }
        const idx = Math.floor(Math.random() * tools.length);
        result.textContent = "可以試試看：「" + tools[idx] + "」。";
    });
});

// =========================
// 4. 呼吸練習動畫
// =========================
document.addEventListener("DOMContentLoaded", function () {
    const circle = document.getElementById("breath-circle");
    const text = document.getElementById("breath-text");
    if (!circle || !text) return;

    const states = [
        { cls: "breath-in", label: "吸氣 4 秒", duration: 4000 },
        { cls: "",          label: "停留 2 秒", duration: 2000 },
        { cls: "breath-out",label: "吐氣 6 秒", duration: 6000 },
        { cls: "",          label: "放鬆一下",  duration: 2000 }
    ];

    let idx = 0;

    function step() {
        const s = states[idx];

        circle.classList.remove("breath-in", "breath-out");
        if (s.cls) {
            circle.classList.add(s.cls);
        }
        text.textContent = s.label;

        idx = (idx + 1) % states.length;
        setTimeout(step, s.duration);
    }

    step();
});

// =========================
// 5.（保留舊的）本地紀錄心情函式
// =========================
function saveMoodRecord(mood) {
    const records = JSON.parse(localStorage.getItem("mood_records") || "[]");
    records.push({
        date: new Date().toLocaleDateString(),
        mood: mood
    });
    localStorage.setItem("mood_records", JSON.stringify(records));
}
