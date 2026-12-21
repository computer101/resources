"""Posts to the GATE 2027 High-Yield Telegram group.

MODE=daily  : sends today's post (IST) from telegram-posts.json to its paper's topic.
MODE=outbox : sends every message in telegram-outbox.json that hasn't been sent yet.
Results go to telegram-sent.json so nothing is sent twice.
"""
import datetime, json, os, sys, urllib.error, urllib.request

CHAT = "-1006096751537"
TOPICS = {"General": None, "EC": 15, "CS": 16, "DA": 17, "EE": 18}
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
LOG = "telegram-sent.json"


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def api(method, payload):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)


def send(text, topic="General", buttons=None):
    p = {"chat_id": CHAT, "text": text, "link_preview_options": {"is_disabled": True}}
    if TOPICS.get(topic):
        p["message_thread_id"] = TOPICS[topic]
    if buttons:
        p["reply_markup"] = {"inline_keyboard": [[{"text": l, "url": u}] for l, u in buttons]}
    r = api("sendMessage", p)
    res = {"topic": topic, "ok": bool(r.get("ok")),
           "message_id": (r.get("result") or {}).get("message_id"), "error": r.get("description")}
    print(json.dumps(res))
    return res


def main():
    log = load(LOG, {"daily": {}, "outbox": {}})
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    stamp = now.strftime("%Y-%m-%d %H:%M IST")
    failed = False
    if not TOKEN:
        log["last_error"] = f"{stamp}: TELEGRAM_BOT_TOKEN secret is missing"
        failed = True
    elif os.environ.get("MODE") == "outbox":
        for m in load("telegram-outbox.json", []):
            if m["id"] in log["outbox"]:
                continue
            res = send(m["text"], m.get("topic", "General"), m.get("buttons"))
            log["outbox"][m["id"]] = {"at": stamp, **res}
            failed |= not res["ok"]
    else:
        date = (os.environ.get("POST_DATE") or "").strip() or now.strftime("%Y-%m-%d")
        post = load("telegram-posts.json", {}).get(date)
        if date in log["daily"]:
            print("already sent", date)
        elif not post:
            print("no post for", date)
        else:
            papers = post["text"].split(" · ")[1].split(" + ")  # e.g. "CS" or "EC + DA"
            results = [send(post["text"], p if p in TOPICS else "General", post["buttons"]) for p in papers]
            log["daily"][date] = {"at": stamp, "results": results}
            failed |= not all(r["ok"] for r in results)
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
