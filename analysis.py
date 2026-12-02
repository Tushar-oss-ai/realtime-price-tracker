import numpy as np, pandas as pd

def to_bars(df, freq="5s"):
    """Raw ticks -> OHLC bars."""
    df = df.copy()
    df["ts"] = pd.to_datetime(df["ts"], unit="ms", utc=True).dt.tz_convert("Asia/Kolkata")
    s = df.set_index("ts")["price"]
    bars = s.resample(freq).ohlc().ffill()
    bars["volume"] = df.set_index("ts")["qty"].resample(freq).sum()
    return bars.dropna()

def add_indicators(bars, fast=10, slow=30, bb=20, rsi_n=14):
    b = bars.copy()
    b["sma_fast"] = b["close"].rolling(fast).mean()
    b["sma_slow"] = b["close"].rolling(slow).mean()
    # Bollinger bands
    m, sd = b["close"].rolling(bb).mean(), b["close"].rolling(bb).std()
    b["bb_up"], b["bb_lo"] = m + 2 * sd, m - 2 * sd
    # RSI
    d = b["close"].diff()
    gain = d.clip(lower=0).ewm(alpha=1/rsi_n, adjust=False).mean()
    loss = (-d.clip(upper=0)).ewm(alpha=1/rsi_n, adjust=False).mean()
    b["rsi"] = 100 - 100 / (1 + gain / loss.replace(0, np.nan))
    # z-score anomaly
    b["z"] = (b["close"] - m) / sd
    # crossover signals
    above = b["sma_fast"] > b["sma_slow"]
    b["signal"] = np.where(above & ~above.shift(1, fill_value=False), "BUY",
                  np.where(~above & above.shift(1, fill_value=False), "SELL", ""))
    return b

def correlation(bars_by_symbol):
    """Correlation of returns across symbols."""
    rets = pd.DataFrame({k: v["close"].pct_change() for k, v in bars_by_symbol.items()})
    return rets.dropna(how="all").corr()
