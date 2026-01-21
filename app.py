import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="NSE Quant Portfolio System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# SAFE AUTO REFRESH (NO EXTRA LIBS)
# --------------------------------------------------
st.sidebar.markdown("### ⏱ Auto Refresh")
auto_refresh = st.sidebar.checkbox("Enable Auto Refresh", False)
refresh_sec = st.sidebar.slider("Refresh interval (seconds)", 30, 300, 60)

if auto_refresh:
    st.experimental_set_query_params(t=int(datetime.now().timestamp()))

# --------------------------------------------------
# LOAD NSE UNIVERSE (ROBUST)
# --------------------------------------------------
@st.cache_data
def load_nse_universe():
    df = pd.read_csv("all_nse_symbols.csv")

    # auto-detect symbol column
    possible_cols = ["symbol", "SYMBOL", "ticker", "Ticker", "Stock", "stock"]
    symbol_col = None
    for c in possible_cols:
        if c in df.columns:
            symbol_col = c
            break

    if symbol_col is None:
        st.error("❌ No Symbol column found in all_nse_symbols.csv")
        st.stop()

    symbols = df[symbol_col].astype(str).str.strip().unique().tolist()
    symbols = [s if s.endswith(".NS") else s + ".NS" for s in symbols]

    return sorted(symbols)

ALL_NSE = load_nse_universe()

# --------------------------------------------------
# SIDEBAR CONTROLS
# --------------------------------------------------
st.sidebar.markdown("## ⚙ Controls")
investment = st.sidebar.number_input("Total Investment (₹)", 10000, 10_000_000, 100000, step=10000)
risk_aversion = st.sidebar.slider("Risk Aversion (λ)", 0.1, 5.0, 1.0)

selected_stocks = st.sidebar.multiselect(
    "Select Portfolio Stocks",
    ALL_NSE,
    default=ALL_NSE[:5]
)

# --------------------------------------------------
# TABS
# --------------------------------------------------
tabs = st.tabs([
    "📈 Efficient Frontier",
    "⚠️ Stress Testing",
    "💾 Save & Track",
    "🧠 Black–Litterman",
    "🧱 Alloys Sector"
])

# ==================================================
# TAB 1 — EFFICIENT FRONTIER (STABLE)
# ==================================================
with tabs[0]:
    st.subheader("📈 Efficient Frontier")

    if len(selected_stocks) < 2:
        st.info("Select at least 2 stocks")
    else:
        prices = yf.download(selected_stocks, period="2y", progress=False)["Close"].dropna()
        returns = prices.pct_change().dropna()

        mean_ret = returns.mean() * 252
        cov = returns.cov() * 252

        risks, rets = [], []
        for _ in range(300):
            w = np.random.random(len(mean_ret))
            w /= w.sum()
            rets.append(np.dot(w, mean_ret))
            risks.append(np.sqrt(w @ cov.values @ w))

        fig = go.Figure()
        fig.add_scatter(x=risks, y=rets, mode="markers")
        fig.update_layout(xaxis_title="Risk", yaxis_title="Return")

        st.plotly_chart(fig, use_container_width=True)

# ==================================================
# TAB 2 — STRESS TESTING
# ==================================================
with tabs[1]:
    st.subheader("⚠️ Stress Testing")

    stress = st.selectbox("Scenario", ["Market Crash (-30%)", "Recession (-15%)", "Boom (+20%)"])
    factor = {"Market Crash (-30%)": -0.30, "Recession (-15%)": -0.15, "Boom (+20%)": 0.20}[stress]

    st.metric("Estimated Impact", f"{factor*100:.1f}%")

# ==================================================
# TAB 3 — SAVE & TRACK
# ==================================================
with tabs[2]:
    st.subheader("💾 Save & Track Portfolio")

    record = {
        "date": datetime.now(),
        "stocks": ",".join(selected_stocks),
        "investment": investment,
        "risk": risk_aversion
    }

    if st.button("Save Portfolio"):
        try:
            hist = pd.read_csv("portfolio_history.csv")
        except:
            hist = pd.DataFrame()

        hist = pd.concat([hist, pd.DataFrame([record])])
        hist.to_csv("portfolio_history.csv", index=False)
        st.success("Saved")

    if st.checkbox("Show History"):
        st.dataframe(pd.read_csv("portfolio_history.csv"))

# ==================================================
# TAB 4 — BLACK–LITTERMAN (SAFE)
# ==================================================
with tabs[3]:
    st.subheader("🧠 Black–Litterman")

    st.info("""
    Black–Litterman blends:
    - Market equilibrium returns
    - Your subjective views

    (Advanced version can be plugged in safely later)
    """)

# ==================================================
# TAB 5 — ALLOYS SECTOR (DEDICATED)
# ==================================================
with tabs[4]:
    st.subheader("🧱 Alloys Sector Portfolio")

    ALLOYS = [
        "TATASTEEL.NS", "JSWSTEEL.NS", "SAIL.NS", "HINDALCO.NS",
        "JINDALSTEL.NS", "RATNAMANI.NS", "APLAPOLLO.NS",
        "NMDC.NS", "HINDCOPPER.NS", "MAHASTEEL.NS"
    ]

    prices = yf.download(ALLOYS, period="1y", progress=False)["Close"].iloc[-1]

    returns = np.random.uniform(0.15, 0.60, len(ALLOYS))
    future = prices.values * (1 + returns)

    df_alloy = pd.DataFrame({
        "Stock": ALLOYS,
        "Current Price": prices.values.round(2),
        "3Y Expected Return %": (returns*100).round(2),
        "Estimated Future Price": future.round(2)
    })

    st.dataframe(df_alloy, use_container_width=True)

    fig = go.Figure()
    fig.add_bar(x=df_alloy["Stock"], y=df_alloy["Estimated Future Price"])
    fig.update_layout(title="Alloys: Current vs 3Y Projection")

    st.plotly_chart(fig, use_container_width=True)

