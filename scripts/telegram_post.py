"""Posts to the GATE 2027 High-Yield Telegram group.

MODE=daily  : sends today's posts (IST) from telegram-posts.json, one per paper topic.
MODE=outbox : sends every message in telegram-outbox.json that hasn't been sent yet.
Results go to telegram-sent.json so nothing is sent twice.
"""
import datetime, json, os, sys, time, urllib.error, urllib.request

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
    for attempt in range(4):  # retry dropped connections
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            r = json.load(e)
            wait = (r.get("parameters") or {}).get("retry_after")
            if e.code == 429 and wait and attempt < 3:
                time.sleep(wait + 1)
                continue
            return r
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            if attempt == 3:
                return {"ok": False, "description": f"network error: {type(e).__name__}"}
            time.sleep(3 * (attempt + 1))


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


def save(log):
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)


def main():
    log = load(LOG, {"daily": {}, "outbox": {}})
    now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=5, minutes=30)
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
            if res["ok"]:  # failed ones stay unsent and are retried next run
                log["outbox"][m["id"]] = {"at": stamp, **res}
            else:
                log["last_error"] = f"{stamp}: {m['id']}: {res['error']}"
            save(log)
            failed |= not res["ok"]
            time.sleep(1)
    else:
        date = (os.environ.get("POST_DATE") or "").strip() or now.strftime("%Y-%m-%d")
        post = load("telegram-posts.json", {}).get(date)
        if date in log["daily"]:
            print("already sent", date)
        elif not post:
            print("no post for", date)
        else:
            results = [send(x["text"], x.get("topic", "General"), x.get("buttons")) for x in post]
            log["daily"][date] = {"at": stamp, "results": results}
            failed |= not all(r["ok"] for r in results)
    save(log)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
