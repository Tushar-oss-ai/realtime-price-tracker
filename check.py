import sqlite3
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
conn = sqlite3.connect("ticks.db")
rows = conn.execute("SELECT symbol, COUNT(*), MAX(ts) FROM ticks GROUP BY symbol").fetchall()

print("Now (IST):", datetime.now(IST).strftime("%H:%M:%S"))
for sym, n, last in rows:
    t = datetime.fromtimestamp(last / 1000, IST).strftime("%H:%M:%S")
    print(f"{sym:10} rows={n:7}  last tick={t}")
    