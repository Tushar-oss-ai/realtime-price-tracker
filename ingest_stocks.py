import time, datetime as dt, yfinance as yf
from zoneinfo import ZoneInfo
from db import get_conn
from config import STOCKS, STOCK_POLL_SECONDS

IST = ZoneInfo("Asia/Kolkata")
conn = get_conn()
tickers = {s: yf.Ticker(s) for s in STOCKS}

def market_open():
    now = dt.datetime.now(IST)
    return now.weekday() < 5 and dt.time(9, 15) <= now.time() <= dt.time(15, 30)

while True:
    if not market_open():
        print("market closed, sleeping 60s")
        time.sleep(60)
        continue
    now_ms = int(time.time() * 1000)
    rows = []
    for sym, t in tickers.items():
        try:
            price = t.fast_info["last_price"]
            rows.append((now_ms, sym, float(price), 0.0))
        except Exception as e:
            print(sym, "failed:", e)
    if rows:
        conn.executemany("INSERT INTO ticks VALUES (?,?,?,?)", rows)
        conn.commit()
    time.sleep(STOCK_POLL_SECONDS)
    