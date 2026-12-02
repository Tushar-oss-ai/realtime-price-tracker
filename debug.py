import sqlite3, pandas as pd
from analysis import to_bars, add_indicators

conn = sqlite3.connect("ticks.db")
df = pd.read_sql("SELECT * FROM ticks WHERE symbol='BTCUSDT'", conn)
print("raw rows:", len(df))

df = df.sort_values("ts")
gap = df["ts"].diff() > 60_000
print("gaps found:", int(gap.sum()))
df = df[gap.cumsum() == gap.cumsum().max()]
print("rows after gap filter:", len(df))
print("from:", pd.to_datetime(df.ts.min(), unit="ms", utc=True).tz_convert("Asia/Kolkata"))
print("to  :", pd.to_datetime(df.ts.max(), unit="ms", utc=True).tz_convert("Asia/Kolkata"))

bars = to_bars(df, "1min")
print("1min bars:", len(bars))
print("bars after indicators + dropna:", len(add_indicators(bars).dropna()))