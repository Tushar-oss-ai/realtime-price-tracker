import sqlite3, pandas as pd
conn = sqlite3.connect("ticks.db")
df = pd.read_sql("SELECT ts FROM ticks WHERE symbol='BTCUSDT' ORDER BY ts", conn)
t = pd.to_datetime(df.ts, unit="ms", utc=True).dt.tz_convert("Asia/Kolkata")
g = t.diff().dt.total_seconds()
for i in g[g > 60].index:
    print("data stopped:", t[i - 1], " resumed:", t[i], f" ({g[i]/60:.1f} min)")
    