import datetime
import json
import sys
import urllib.request

from assistant_ctx import _load, _save, morning_text

PRESET = {"id": "morning-weather", "repeat": "daily", "time": "08:00", "date": "", "text": "上海天气晨报", "last_sent": ""}

def ensure_preset():
    items = _load("reminders.json", [])
    if not any(i.get("id") == "morning-weather" for i in items):
        items.append(dict(PRESET))
        _save("reminders.json", items)
    return items

def owner_id():
    data = _load("owner.json", {})
    return data.get("owner_id") or (data.get("owner_ids") or [None])[0]

def main():
    dry = "--dry-run" in sys.argv
    items = ensure_preset()
    tz = datetime.timezone(datetime.timedelta(hours=8))
    now = datetime.datetime.now(tz)
    stamp = now.strftime("%Y-%m-%d %H:%M")
    changed = False
    for item in items:
        if item.get("time") != now.strftime("%H:%M"):
            continue
        if item.get("repeat") == "once" and item.get("date") != now.strftime("%Y-%m-%d"):
            continue
        if item.get("last_sent") == stamp:
            continue
        if item.get("id") == "morning-weather":
            text = morning_text(json, urllib.request)
        else:
            text = "提醒：" + item.get("text", "")
        if dry:
            print("[dry-run]", stamp, text[:500])
            continue
        oid = owner_id()
        if not oid:
            print("no owner_id, skip")
            continue
        import ilink
        ilink.cmd_proactive(oid, text)
        item["last_sent"] = stamp
        changed = True
        print("sent", stamp, item.get("id"))
    if changed:
        _save("reminders.json", items)
    print("tick", stamp, "dry" if dry else "live")

if __name__ == "__main__":
    main()
