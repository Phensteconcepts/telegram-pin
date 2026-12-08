import os, json, requests
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["BOT_TOKEN"]
DEFAULT_CHAT = os.environ["CHAT_ID"]
api = f"https://api.telegram.org/bot{TOKEN}"
tz = ZoneInfo("Africa/Lagos")
now = datetime.now(tz)

with open("schedule.json") as f:
    items = json.load(f)

for item in items:
    if item.get("sent"):
        continue
    when = datetime.strptime(item["time"], "%Y-%m-%d %H:%M").replace(tzinfo=tz)
    if when > now:
        continue

    chat = item.get("chat_id", DEFAULT_CHAT)

    r = requests.post(f"{api}/sendMessage",
                      json={"chat_id": chat, "text": item["message"]})
    r.raise_for_status()
    msg_id = r.json()["result"]["message_id"]

    item["sent"] = True
    with open("schedule.json", "w") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)

    p = requests.post(f"{api}/pinChatMessage",
                      json={"chat_id": chat, "message_id": msg_id})
    print("Sent", item["time"], "to", chat, "| pin status:", p.status_code)
