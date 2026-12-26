import os, json, requests
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["BOT_TOKEN"]
DEFAULT_CHAT = os.environ["CHAT_ID"]
api = f"https://api.telegram.org/bot{TOKEN}"
tz = ZoneInfo("Africa/Lagos")
now = datetime.now(tz)
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
MAX_LATE_MIN = 180  # skip a daily message if it's over 3 hours late


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def send(chat, text):
    r = requests.post(f"{api}/sendMessage",
                      json={"chat_id": chat, "text": text})
    r.raise_for_status()
    return r.json()["result"]["message_id"]


def pin(chat, msg_id):
    p = requests.post(f"{api}/pinChatMessage",
                      json={"chat_id": chat, "message_id": msg_id})
    return p.status_code


# ---- one-time messages ----
items = load("schedule.json")
for item in items:
    if item.get("sent"):
        continue
    when = datetime.strptime(item["time"], "%Y-%m-%d %H:%M").replace(tzinfo=tz)
    if when > now:
        continue
    chat = item.get("chat_id", DEFAULT_CHAT)
    msg_id = send(chat, item["message"])
    item["sent"] = True
    save("schedule.json", items)
    print("Sent", item["time"], "to", chat, "| pin:", pin(chat, msg_id))

# ---- daily messages ----
today = now.strftime("%Y-%m-%d")
daily = load("recurring.json")
for item in daily:
    if item.get("last_sent") == today:
        continue
    days = item.get("days")
    if days and DAYS[now.weekday()] not in [d.lower() for d in days]:
        continue
    hh, mm = map(int, item["time"].split(":"))
    due = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if due > now:
        continue
    late = (now - due).total_seconds() / 60
    if late > MAX_LATE_MIN:
        item["last_sent"] = today
        save("recurring.json", daily)
        print("Skipped (too late):", item["time"])
        continue
    chat = item.get("chat_id", DEFAULT_CHAT)
    msg_id = send(chat, item["message"])
    item["last_sent"] = today
    save("recurring.json", daily)
    print("Daily sent", item["time"], "to", chat, "| pin:", pin(chat, msg_id))
