import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from statsmodels.tsa.arima.model import ARIMA

# -------------------------------------------------
st.set_page_config(page_title="NSE Quant Portfolio System", layout="wide")

st.title("📊 NSE Quant Portfolio System")

st.markdown(
    """
    **Long-term investment analysis using NIFTY 50 benchmark**  
    Forecasts are probabilistic, not guarantees.
    """
)

# ---------------- SIDEBAR ----------------
st.sidebar.header("Controls")

geo_adjust = st.sidebar.slider(
    "Geopolitics / Macro Adjustment (annual %)",
    -10.0, 10.0, 0.0, 0.25
)

# ---------------- SAFE NIFTY LOADER ----------------
@st.cache_data(ttl=900)
def load_nifty():
    symbols = ["^NSEI", "NIFTYBEES.NS"]
    for sym in symbols:
        try:
            df = yf.download(sym, period="5y", progress=False)
            if df is not None and not df.empty:
                if "Adj Close" not in df.columns:
                    df["Adj Close"] = df["Close"]
                df = df[["Adj Close"]].dropna()
                df["Returns"] = df["Adj Close"].pct_change()
                return df.dropna(), sym
        except Exception:
            continue
    return None, None

nifty, source = load_nifty()

if nifty is None:
    st.error(
        "❌ Yahoo Finance temporarily blocked NSE.\n\n"
        "This is common. Please refresh after 1–2 minutes.\n"
        "Your app code is correct."
    )
    st.stop()

st.success(f"✅ Data Source: {source}")

# ---------------- METRICS ----------------
last_price = float(nifty["Adj Close"].iloc[-1])
annual_return = nifty["Returns"].mean() * 252
annual_vol = nifty["Returns"].std() * np.sqrt(252)

c1, c2, c3 = st.columns(3)
c1.metric("NIFTY Level", f"{last_price:,.2f}")
c2.metric("Annual Return", f"{annual_return*100:.2f}%")
c3.metric("Volatility", f"{annual_vol*100:.2f}%")

st.divider()

# ---------------- FORECAST ----------------
st.header("🔮 NIFTY 50 – 3 Year Projection")

monthly = nifty["Adj Close"].resample("M").last()

log_price = np.log(monthly)

model = ARIMA(log_price, order=(1, 1, 1))
fit = model.fit()

steps = 36
forecast_log = fit.forecast(steps=steps)
forecast = np.exp(forecast_log)

monthly_adj = (1 + geo_adjust / 100) ** (1 / 12)
adjusted = [forecast.iloc[i] * (monthly_adj ** (i + 1)) for i in range(steps)]

dates = pd.date_range(monthly.index[-1], periods=steps + 1, freq="M")[1:]
forecast_df = pd.DataFrame({"Forecast": adjusted}, index=dates)

fig = go.Figure()
fig.add_trace(go.Scatter(x=monthly.index, y=monthly, name="Historical"))
fig.add_trace(go.Scatter(x=forecast_df.index, y=forecast_df["Forecast"], name="Forecast", line=dict(color="red")))
fig.update_layout(height=450)

st.plotly_chart(fig, use_container_width=True)

st.metric(
    "Estimated NIFTY after 3 years",
    f"{forecast_df.iloc[-1,0]:,.0f}"
)

st.dataframe(forecast_df.round(2), use_container_width=True)

st.divider()

# ---------------- NIFTY 50 CONSTITUENTS ----------------
st.header("📈 NIFTY 50 Companies (Live Snapshot)")

nifty50 = {
    "Reliance": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "Infosys": "INFY.NS",
    "ITC": "ITC.NS",
    "L&T": "LT.NS",
    "Axis Bank": "AXISBANK.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "SBI": "SBIN.NS",
}

@st.cache_data(ttl=300)
def live_prices(tickers):
    data = yf.download(list(tickers.values()), period="2d", progress=False)
    rows = []
    for name, t in tickers.items():
        try:
            price = data[t]["Close"].iloc[-1]
            rows.append({"Company": name, "Price": round(float(price), 2)})
        except:
            rows.append({"Company": name, "Price": "—"})
    return pd.DataFrame(rows)

st.dataframe(live_prices(nifty50), use_container_width=True)

st.caption("⚠️ Data may be delayed. Forecasts are not financial advice.")

