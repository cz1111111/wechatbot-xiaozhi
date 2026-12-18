import datetime
import glob
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

def _load(name, default):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def _save(name, obj):
    os.makedirs(DATA, exist_ok=True)
    tmp = os.path.join(DATA, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, os.path.join(DATA, name))

def memory_context():
    mem = _load("memory.json", [])
    if not mem:
        return ""
    return "" + "；".join(str(x) for x in mem[-50:])

def todos_text():
    todos = [t for t in _load("todos.json", []) if not t.get("done")]
    if not todos:
        return "今日待办：无"
    return "今日待办：\n" + "\n".join(str(i + 1) + ". " + t.get("text", "") for i, t in enumerate(todos))

CN_NUM = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12}

def _hour(s):
    return int(s) if s.isdigit() else CN_NUM.get(s)

def handle_reminder(text):
    m = re.search(r"(每天|明天|今天)?\s*(上午|早上|下午|晚上|中午)?\s*(\d{1,2}|[一二两三四五六七八九十]{1,3})[:：点](\d{1,2})?分?\s*提醒我(.+)", text)
    if not m:
        return None
    repeat_word, period, hour_s, minute_s, what = m.groups()
    hour = _hour(hour_s)
    if hour is None:
        return None
    if period in ("下午", "晚上") and hour < 12:
        hour += 12
    if period == "中午" and hour < 12:
        hour = 12
    minute = int(minute_s) if minute_s else 0
    if hour > 23 or minute > 59:
        return "这个时间我没看懂，换个说法试试，比如：每天8点提醒我喝水"
    tz = datetime.timezone(datetime.timedelta(hours=8))
    now = datetime.datetime.now(tz)
    date = ""
    repeat = "daily" if repeat_word == "每天" else "once"
    if repeat == "once":
        day = now.date() + datetime.timedelta(days=1 if repeat_word == "明天" else 0)
        if repeat_word != "明天" and (hour, minute) <= (now.hour, now.minute):
            day += datetime.timedelta(days=1)
        date = day.isoformat()
    items = _load("reminders.json", [])
    items.append({"id": "r" + now.strftime("%Y%m%d%H%M%S"), "repeat": repeat, "time": "%02d:%02d" % (hour, minute), "date": date, "text": what.strip(" 。"), "last_sent": ""})
    _save("reminders.json", items)
    when = "每天" if repeat == "daily" else date
    return "好，记下了：" + when + " " + "%02d:%02d" % (hour, minute) + " 提醒你" + what.strip(" 。")

def handle_todo(text):
    todos = _load("todos.json", [])
    m = re.search(r"(?:加待办|添加待办|新增待办)[:：]?\s*(.+)", text)
    if m:
        todos.append({"text": m.group(1).strip(" 。"), "done": False})
        _save("todos.json", todos)
        return "已加待办：" + m.group(1).strip(" 。")
    if "待办列表" in text or text.strip() in ("待办", "看待办"):
        return todos_text()
    m = re.search(r"完成待办\s*(\d+)", text)
    if m:
        open_todos = [t for t in todos if not t.get("done")]
        idx = int(m.group(1)) - 1
        if 0 <= idx < len(open_todos):
            open_todos[idx]["done"] = True
            _save("todos.json", todos)
            return "已完成：" + open_todos[idx].get("text", "")
        return "没找到这个编号的待办"
    return None

def handle_command(text):
    if "晨报" in text or "还没有给我发" in text or ("天气" in text and "待办" in text) or ("热点" in text and "简报" in text):
        import urllib.request
        return morning_text(json, urllib.request)
    if "记住" in text:
        note = text.split("记住", 1)[1].strip(" ：:，。")
        if note:
            mem = _load("memory.json", [])
            mem.append(note)
            _save("memory.json", mem[-200:])
            return "记住了：" + note
    reply = handle_reminder(text)
    if reply:
        return reply
    return handle_todo(text)

def extract_doc(path, file_name=""):
    name = (file_name or path or "").lower()
    try:
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            text = "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
        elif name.endswith(".docx"):
            import docx
            text = "\n".join(p.text for p in docx.Document(path).paragraphs)
        elif name.endswith((".xlsx", ".xlsm")):
            import openpyxl
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            rows = []
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    rows.append("\t".join(str(c) for c in row if c is not None))
            text = "\n".join(rows)
        elif name.endswith((".txt", ".md", ".csv", ".log", ".json")):
            with open(path, encoding="utf-8", errors="ignore") as f:
                text = f.read()
        else:
            return "" + (file_name or path) + "（这个格式我暂时读不了）"
    except Exception as e:
        return "" + (file_name or path) + " 读取失败：" + str(e)[:100]
    return "" + (file_name or "") + "\n" + text[:8000] + "\n请总结这份文档并回答用户问题。"

def trendradar_text():
    try:
        files = sorted(glob.glob("/opt/trendradar/output/**/*.html", recursive=True), key=os.path.getmtime, reverse=True)
        if not files:
            return ""
        from bs4 import BeautifulSoup
        with open(files[0], encoding="utf-8", errors="ignore") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
        seen = []
        for tag in soup.find_all(["h1", "h2", "h3", "a"]):
            t = tag.get_text(" ", strip=True)
            if len(t) >= 8 and t not in seen and "TrendRadar" not in t:
                seen.append(t)
            if len(seen) >= 5:
                break
        if not seen:
            return ""
        return "热点简报：\n" + "\n".join(str(i + 1) + ". " + t for i, t in enumerate(seen))
    except Exception:
        return ""

def morning_text(json_mod, urllib_request):
    parts = ["早上好！"]
    try:
        from weather_ctx import weather_context
        wx = weather_context("上海今天天气怎么样", json_mod, urllib_request)
        if wx:
            parts.append(wx)
    except Exception:
        pass
    parts.append(todos_text())
    hot = trendradar_text()
    if hot:
        parts.append(hot)
    return "\n".join(parts)
