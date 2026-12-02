import time
import pandas as pd, streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from db import get_conn
from config import CRYPTO, STOCKS
from analysis import to_bars, add_indicators, correlation
from alerts import send_alert

st.set_page_config(page_title="Price Tracker", layout="wide")
st.title("Live Price Tracker")

symbols = [s.upper() for s in CRYPTO] + STOCKS
sym = st.sidebar.selectbox("Symbol", symbols)
freq = st.sidebar.selectbox("Bar size", ["1s", "5s", "15s", "1min"], index=1)
lookback = st.sidebar.slider("Lookback (min)", 5, 240, 30)
fast = st.sidebar.slider("Fast SMA", 5, 50, 10)
slow = st.sidebar.slider("Slow SMA", 10, 200, 30)
z_alert = st.sidebar.slider("Alert z-score", 2.0, 5.0, 3.0)

def load(symbol):
    since = int((time.time() - lookback * 60) * 1000)
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM ticks WHERE symbol=? AND ts>?", conn, params=(symbol, since))
    conn.close()
    return df

@st.fragment(run_every=2)
def panel():
    df = load(sym)
    if len(df) < 5:
        st.warning(f"Not enough data for {sym}. Is the right ingestor running?")
        return
    b = add_indicators(to_bars(df, freq), fast, slow)
    last = b.iloc[-1]
    st.caption(f"Last bar: {b.index[-1]}  |  refreshed: {pd.Timestamp.now(tz='Asia/Kolkata').strftime('%H:%M:%S')}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Price", f"{last.close:,.2f}", f"{last.close - b.close.iloc[-2]:+.2f}")
    c2.metric("RSI", f"{last.rsi:.1f}")
    c3.metric("Z-score", f"{last.z:.2f}")
    c4.metric("Last signal", next((s for s in b.signal[::-1] if s), "-"))

    if abs(last.z) > z_alert:
        send_alert(f"{sym}-z", f"{sym}: z-score {last.z:.2f}, price {last.close:,.2f}")

    fig = make_subplots(rows=3, cols=1, shared_xaxes=True,
                        row_heights=[0.6, 0.2, 0.2], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(x=b.index, open=b.open, high=b.high,
                                 low=b.low, close=b.close, name="OHLC"), row=1, col=1)
    for col, name in [("sma_fast", f"SMA{fast}"), ("sma_slow", f"SMA{slow}"),
                      ("bb_up", "BB up"), ("bb_lo", "BB low")]:
        fig.add_scatter(x=b.index, y=b[col], name=name, line=dict(width=1), row=1, col=1)
    for sig, color, sym_ in [("BUY", "green", "triangle-up"), ("SELL", "red", "triangle-down")]:
        pts = b[b.signal == sig]
        fig.add_scatter(x=pts.index, y=pts.close, mode="markers", name=sig,
                        marker=dict(color=color, size=11, symbol=sym_), row=1, col=1)
    fig.add_trace(go.Bar(x=b.index, y=b.volume, name="Volume"), row=2, col=1)
    fig.add_scatter(x=b.index, y=b.rsi, name="RSI", row=3, col=1)
    fig.add_hline(y=70, line_dash="dot", row=3, col=1)
    fig.add_hline(y=30, line_dash="dot", row=3, col=1)
    fig.update_layout(height=750, xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

@st.fragment(run_every=10)
def corr_panel():
    st.subheader("Return correlation")
    bars = {}
    for s in symbols:
        d = load(s)
        if len(d) > 20:
            bars[s] = to_bars(d, "15s")
    if len(bars) >= 2:
        c = correlation(bars)
        st.plotly_chart(go.Figure(go.Heatmap(z=c.values, x=c.columns, y=c.index,
                        zmin=-1, zmax=1, colorscale="RdBu")), use_container_width=True)

panel()
corr_panel()
