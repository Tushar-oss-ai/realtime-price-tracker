# Real-Time Price Tracker

A real-time analytics project that streams live **crypto** prices (Binance WebSocket) and **Indian stock** prices (NSE via yfinance), stores them in a database, runs technical and statistical analysis on the fly, and shows everything on a self-refreshing dashboard.

> **Disclaimer:** This is an educational project. Nothing here is financial advice.


---

## Features

- **Live ingestion**
  - Crypto: BTC/USDT, ETH/USDT, SOL/USDT trades via the Binance public WebSocket, with auto-reconnect and batched writes.
  - Stocks: RELIANCE, TCS, INFY and the Nifty 50 index, polled every 20 seconds, only during NSE market hours (9:15 AM to 3:30 PM IST, Mon to Fri).
- **Storage**: SQLite in WAL mode, so the dashboard can read while the ingestors write.
- **Analysis**
  - Tick data resampled to OHLC bars (1s, 5s, 15s, 1min)
  - Fast/slow SMA crossover signals (BUY/SELL markers)
  - Bollinger Bands, RSI, rolling z-score anomaly flags
  - Rolling volatility, rolling VWAP, return distribution histogram
  - Machine-learning anomaly detection with Isolation Forest
  - Cross-symbol return correlation heatmap
- **Dashboard**: Streamlit + Plotly, auto-refreshing every 2 seconds, with sidebar controls for symbol, bar size, lookback window and indicator parameters.
- **Alerts**: optional Telegram alerts when a z-score threshold is crossed.
- **Backtesting**: vectorised SMA-crossover backtester with transaction fees, no look-ahead bias, buy-and-hold comparison, Sharpe ratio and max drawdown.
- **Data-quality tools**: scripts to inspect the database and detect gaps in the collected data.

---

## Architecture

```
 Binance WebSocket ──► ingest_crypto.py ─┐
                                         ├──► SQLite (ticks.db) ──► analysis.py ──► dashboard.py (Streamlit)
 yfinance (NSE)    ──► ingest_stocks.py ─┘                              │
                                                                        ├──► alerts.py (Telegram)
                                                                        └──► backtest.py
```

Ingestion and visualisation run as **separate processes**, so either can be restarted or replaced independently.

---

## Project structure

```
price-tracker/
├── config.py          # symbols, polling interval, database path
├── db.py              # shared SQLite connection (WAL mode)
├── ingest_crypto.py   # Binance WebSocket ingestor
├── ingest_stocks.py   # yfinance poller (NSE market hours only)
├── analysis.py        # OHLC bars, indicators, ML anomalies, correlation
├── alerts.py          # Telegram alerts
├── dashboard.py       # Streamlit dashboard
├── backtest.py        # SMA crossover backtester
├── check.py           # quick DB status: row counts and last tick per symbol
├── gaps.py            # count gaps in the data per symbol
├── gaps2.py           # print exactly when each gap started and ended
├── requirements.txt
└── README.md
```

---

## Setup

Requires **Python 3.10 or newer**.

```bash
git clone https://github.com/<Tushar-oss-ai>/realtime-price-tracker.git
cd realtime-price-tracker

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

### Optional: Telegram alerts

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Message your bot once, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your chat ID.
3. Set environment variables (never commit the token):

```powershell
# Windows PowerShell
$env:TG_TOKEN="your-token"
$env:TG_CHAT_ID="your-chat-id"
```

```bash
# macOS / Linux
export TG_TOKEN="your-token"
export TG_CHAT_ID="your-chat-id"
```

---

## Running

Open **three terminals**, activate the virtual environment in each, then run one command per terminal:

```bash
python ingest_crypto.py
python ingest_stocks.py        # writes only during NSE hours
streamlit run dashboard.py
```

Open **http://localhost:8501** in your browser.

### Utilities

```bash
python check.py                    # are ticks still arriving?
python gaps2.py                    # when did data collection stop and resume?
python backtest.py BTCUSDT 5s      # backtest on BTC with 5-second bars
python backtest.py ETHUSDT 1min    # backtest on ETH with 1-minute bars
```

### Tips

- Crypto trades 24/7. Stocks update only from 9:15 AM to 3:30 PM IST on weekdays, so use crypto to test outside market hours.
- Stocks tick every 20 seconds, so use `1min` bars for them and `1s` or `5s` bars for crypto.
- Indicators need warm-up data. With a 30-bar slow SMA on 1-minute bars, you need at least 30 minutes of data before the line appears.
- Keep the machine awake while collecting. If the computer sleeps, the ingestors stop and the data has gaps.

---

## Findings: does an SMA crossover work?

I backtested a 10/30 SMA crossover (long when the fast average is above the slow one, otherwise flat) on live-collected crypto data, assuming a 0.1% fee per trade and trading on the next bar to avoid look-ahead bias.

| Symbol | Buy & hold | Strategy | Trades |
|---|---|---|---|
| BTCUSDT | -0.20% | -1.35% | 12 |
| ETHUSDT | -0.29% | -2.16% | 16 |

*(Sample: 378 five-second bars, about 31 minutes of unbroken data.)*

**Takeaways**

- The strategy lost to buy-and-hold on both symbols. The losses are close to the total fees paid (12 to 16 trades at 0.1% each), which suggests the signal itself had almost no edge before costs.
- Frequent trading on short bars lets transaction costs dominate. A plain SMA crossover is unlikely to be profitable at this timescale after fees.
- **Limitation:** this sample is very small. These results demonstrate that the backtester works, not that the strategy fails in general. The annualised Sharpe ratio on such a short window is not meaningful.

Next planned test: repeat on several days of continuous 1-minute data and test sensitivity to fee levels.

---

## Lessons learned

- **Time zones:** `pd.Timestamp.now().timestamp()` treats local time as UTC. Timestamps are stored as UTC epoch milliseconds and converted to IST only for display. Using `time.time()` for query cutoffs fixed an empty-dashboard bug.
- **Data gaps:** resampling with forward-fill hides outages and produces fake flat prices. The backtester now uses only the longest unbroken stretch of data.
- **Reliability:** a laptop that goes to sleep silently stops the ingestors. Gap-detection scripts and power settings were needed to keep collection continuous.

---

## Roadmap

- [ ] ARIMA forecast panel (predicted vs actual)
- [ ] Docker Compose with `restart: unless-stopped`
- [ ] Migrate SQLite to PostgreSQL / TimescaleDB
- [ ] Add Kafka or Redis Streams between ingestors and storage
- [ ] Longer backtests with parameter sweeps and a shuffled-signal baseline
- [ ] Automated data cleanup for old ticks

---

## Tech stack

Python, pandas, NumPy, scikit-learn, Plotly, Streamlit, SQLite, websocket-client, yfinance, requests.

---

## License

MIT. See `LICENSE` if you add one.