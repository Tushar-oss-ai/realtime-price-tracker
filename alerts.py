import time, requests
import os
TOKEN = os.getenv("TG_TOKEN", "")
CHAT_ID = os.getenv("TG_CHAT_ID", "")
TOKEN, CHAT_ID = "YOUR_BOT_TOKEN", "YOUR_CHAT_ID"
_last = {}

def send_alert(key, text, cooldown=300):
    if time.time() - _last.get(key, 0) < cooldown:   # avoid spamming
        return
    _last[key] = time.time()
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json={"chat_id": CHAT_ID, "text": text}, timeout=5)
    except Exception as e:
        print("alert failed:", e)
