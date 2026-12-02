import sqlite3, pandas as pd
conn = sqlite3.connect("ticks.db")
for sym in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]:
    df = pd.read_sql("SELECT ts FROM ticks WHERE symbol=?", conn, params=(sym,))
    t = pd.to_datetime(df.ts, unit="ms", utc=True).dt.tz_convert("Asia/Kolkata")
    gap = t.diff().dt.total_seconds()
    print(sym, "rows:", len(df), "| gaps > 60s:", int((gap > 60).sum()),
          "| largest gap (min):", round(gap.max() / 60, 1))