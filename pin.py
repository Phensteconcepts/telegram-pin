import os, requests

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
TEXT = os.environ.get("MESSAGE", "Your message here")

api = f"https://api.telegram.org/bot{TOKEN}"

r = requests.post(f"{api}/sendMessage",
                  json={"chat_id": CHAT_ID, "text": TEXT})
r.raise_for_status()
msg_id = r.json()["result"]["message_id"]

p = requests.post(f"{api}/pinChatMessage",
                  json={"chat_id": CHAT_ID, "message_id": msg_id})
p.raise_for_status()
print("Sent and pinned", msg_id)
