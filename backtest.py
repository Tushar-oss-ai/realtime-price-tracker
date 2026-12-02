import sqlite3, sys
import numpy as np, pandas as pd
from analysis import to_bars, add_indicators

symbol = sys.argv[1] if len(sys.argv) > 1 else "BTCUSDT"
freq = sys.argv[2] if len(sys.argv) > 2 else "5s"
fast, slow = 10, 30
fee = 0.001                      # 0.1% per trade, typical exchange fee

conn = sqlite3.connect("ticks.db")
df = pd.read_sql("SELECT * FROM ticks WHERE symbol=?", conn, params=(symbol,))
df = df.sort_values("ts")
seg = (df["ts"].diff() > 60_000).cumsum()
df = df[seg == seg.value_counts().idxmax()]
b = add_indicators(to_bars(df, freq), fast, slow).dropna()
if b.empty:
    sys.exit("Not enough clean data after filtering. Use smaller bars or collect more data.")

# Position: long (1) when fast SMA > slow SMA, otherwise flat (0).
# shift(1) so we trade on the NEXT bar, avoiding look-ahead bias.
pos = (b["sma_fast"] > b["sma_slow"]).astype(int).shift(1).fillna(0)
ret = b["close"].pct_change().fillna(0)
trades = pos.diff().abs().fillna(0)
strat = pos * ret - trades * fee

bh = (1 + ret).cumprod()
st_ = (1 + strat).cumprod()

periods_per_year = 365 * 24 * 3600 / pd.Timedelta(freq).total_seconds()
sharpe = strat.mean() / strat.std() * np.sqrt(periods_per_year) if strat.std() > 0 else 0

print(f"Symbol: {symbol}  bars: {len(b)}  span: {b.index[0]} -> {b.index[-1]}")
print(f"Buy & hold return : {bh.iloc[-1] - 1:+.2%}")
print(f"Strategy return   : {st_.iloc[-1] - 1:+.2%}")
print(f"Number of trades  : {int(trades.sum())}")
print(f"Sharpe (annualised): {sharpe:.2f}")
print(f"Max drawdown      : {(st_ / st_.cummax() - 1).min():.2%}")