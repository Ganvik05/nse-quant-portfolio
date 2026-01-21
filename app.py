import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="My Portfolio – 3Y Forecast", layout="wide")

st.title("📊 My Portfolio – 3 Year Forecast & Suggestions")

# ---------------------------
# USER CONTROLS
# ---------------------------
scenario = st.selectbox("Scenario", ["Bear", "Base", "Bull"])
risk_style = st.selectbox("Risk Style", ["Conservative", "Moderate", "Aggressive"])
macro_adj = st.slider("Macro / Geopolitics Adjustment (%)", -10, 10, 0) / 100

# ---------------------------
# PORTFOLIO DATA (MANUAL – SAFE)
# ---------------------------
data = [
    ("Suzlon", "Power", 27686, 27.32, 0.18),
    ("KPIT Technologies", "IT", 63549.3, 1730, 0.20),
    ("Equitas SFB", "Finance", 80765.3, 86.5, 0.15),
    ("Easy Trip Planners", "Travel", 19170, 44.5, 0.17),
    ("Piramal Pharma", "Pharma", 15511, 155, 0.14),
    ("OLA Electric Mobility", "EV", 57557.5, 113, 0.22),
    ("Tata Power", "Power", 34935, 349.35, 0.16),
    ("Bajaj Housing Finance", "Finance", 60615.2, 89.14, 0.11),
    ("ITC Hotels", "Consumer", 74928, 187.3, 0.13),
    ("Jio Financial Services", "Finance", 131625, 263.2, 0.14),
    ("Eternal (Zomato)", "Consumer", 56700, 140, 0.23),
    ("Exicom Tele Systems", "Telecom", 37730.7, 101.7, 0.10),
    ("ITC", "FMCG", 48712.5, 324.75, 0.12),
    ("ICICI Pru Gold ETF", "Commodity", 212768.51, 68.6, 0.08),
    ("Nippon Silver ETF", "Commodity", 310679.99, 72, 0.09),
    ("Motilal Oswal Nasdaq ETF", "Global", 22650, 120, 0.10),
]

df = pd.DataFrame(data, columns=["Name", "Sector", "Invested", "Last", "BaseCAGR"])

# ---------------------------
# SCENARIO MULTIPLIER
# ---------------------------
scenario_mult = {"Bear": 0.8, "Base": 1.0, "Bull": 1.25}[scenario]

# ---------------------------
# FORECAST LOGIC
# ---------------------------
def project_prices(last, cagr):
    adj_cagr = max(cagr * scenario_mult + macro_adj, -0.3)
    y1 = last * (1 + adj_cagr)
    y2 = y1 * (1 + adj_cagr)
    y3 = y2 * (1 + adj_cagr)
    return y1, y2, y3, adj_cagr

def decision_engine(cagr, risk):
    if risk == "Conservative":
        if cagr >= 0.14:
            return "BUY", "Stable business with strong long-term visibility."
        elif cagr >= 0.09:
            return "HOLD", "Decent returns with controlled risk."
        else:
            return "REDUCE", "Returns may not justify capital allocation."

    if risk == "Moderate":
        if cagr >= 0.16:
            return "BUY", "Growth clearly beats market average."
        elif cagr >= 0.11:
            return "HOLD", "Aligned with index-level returns."
        else:
            return "REDUCE", "Underperforming versus opportunity cost."

    if risk == "Aggressive":
        if cagr >= 0.20:
            return "BUY", "High-growth opportunity, volatility acceptable."
        elif cagr >= 0.13:
            return "HOLD", "Moderate upside, some risk."
        else:
            return "REDUCE", "Capital better deployed elsewhere."

# ---------------------------
# APPLY FORECASTS
# ---------------------------
rows = []
for _, r in df.iterrows():
    y1, y2, y3, adj_cagr = project_prices(r["Last"], r["BaseCAGR"])
    decision, reason = decision_engine(adj_cagr, risk_style)

    rows.append({
        "Name": r["Name"],
        "Sector": r["Sector"],
        "Invested": r["Invested"],
        "Last": round(r["Last"], 2),
        "Y1": round(y1, 2),
        "Y2": round(y2, 2),
        "Y3": round(y3, 2),
        "AnnReturn %": round(adj_cagr * 100, 2),
        "Decision": decision,
        "Reason": reason
    })

out = pd.DataFrame(rows)

# ---------------------------
# PORTFOLIO METRICS
# ---------------------------
portfolio_today = out["Invested"].sum()
portfolio_y3 = ((out["Y3"] / out["Last"]) * out["Invested"]).sum()
portfolio_cagr = ((portfolio_y3 / portfolio_today) ** (1/3) - 1) * 100

c1, c2, c3 = st.columns(3)
c1.metric("Portfolio Today", f"₹{portfolio_today:,.0f}")
c2.metric("Value in 3 Years", f"₹{portfolio_y3:,.0f}")
c3.metric("Portfolio CAGR", f"{portfolio_cagr:.2f}%")

# ---------------------------
# TABLE
# ---------------------------
st.subheader("📋 Stock-wise 3 Year Forecast")
st.dataframe(out, use_container_width=True)

# ---------------------------
# CONFIDENCE BAND CHARTS
# ---------------------------
st.subheader("📈 Price Projection Charts (Confidence Bands)")

for _, r in out.iterrows():
    last = r["Last"]
    cagr = r["AnnReturn %"] / 100

    years = [0, 1, 2, 3]
    base = [last, r["Y1"], r["Y2"], r["Y3"]]
    bull = [last * 1.1, r["Y1"] * 1.1, r["Y2"] * 1.1, r["Y3"] * 1.1]
    bear = [last * 0.9, r["Y1"] * 0.9, r["Y2"] * 0.9, r["Y3"] * 0.9]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=years, y=bull,
        fill=None, line=dict(color="green", width=1),
        name="Bull"
    ))

    fig.add_trace(go.Scatter(
        x=years, y=bear,
        fill='tonexty',
        fillcolor='rgba(255,0,0,0.2)',
        line=dict(color="red", width=1),
        name="Bear"
    ))

    fig.add_trace(go.Scatter(
        x=years, y=base,
        line=dict(color="deepskyblue", width=3),
        name="Base"
    ))

    fig.update_layout(
        title=r["Name"],
        xaxis_title="Years",
        yaxis_title="Price (₹)",
        height=300
    )

    st.plotly_chart(fig, use_container_width=True)

