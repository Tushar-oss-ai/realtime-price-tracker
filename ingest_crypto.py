import json, time, websocket
from db import get_conn
from config import CRYPTO

URL = "wss://stream.binance.com:9443/stream?streams=" + "/".join(f"{s}@trade" for s in CRYPTO)
conn = get_conn()
buffer, last_flush = [], time.time()

def flush():
    global buffer, last_flush
    if buffer:
        conn.executemany("INSERT INTO ticks VALUES (?,?,?,?)", buffer)
        conn.commit()
        buffer = []
    last_flush = time.time()

def on_message(ws, msg):
    d = json.loads(msg)["data"]
    buffer.append((d["T"], d["s"], float(d["p"]), float(d["q"])))
    if len(buffer) >= 50 or time.time() - last_flush > 1:
        flush()

while True:
    try:
        websocket.WebSocketApp(URL, on_message=on_message).run_forever(ping_interval=20)
    except Exception as e:
        print("ws error:", e)
    print("reconnecting in 5s...")
    time.sleep(5)
    