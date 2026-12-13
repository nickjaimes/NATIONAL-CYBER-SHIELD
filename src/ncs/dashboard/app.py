"""Streamlit SOC dashboard for NCS. Run: streamlit run src/ncs/dashboard/app.py"""
import os
import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

API = os.getenv("NCS_API_URL", "http://localhost:8080")

st.set_page_config(page_title="NCS — Cyber Shield", layout="wide")
st.title("🛡️ National Cyber Shield & Recovery — SOC View")
st.caption(f"Backend: {API}")

# --- live verdicts ---
@st.cache_data(ttl=5)
def fetch_verdicts(limit=200):
    try:
        r = httpx.get(f"{API}/verdicts", params={"limit": limit}, timeout=5)
        r.raise_for_status()
        return pd.DataFrame(r.json())
    except Exception as e:
        st.error(f"API unreachable: {e}")
        return pd.DataFrame()

col1, col2, col3, col4 = st.columns(4)
df = fetch_verdicts()
if not df.empty:
    col1.metric("Total verdicts", len(df))
    col2.metric("Critical", int((df.get("severity", pd.Series()) == "critical").sum()))
    col3.metric("High", int((df.get("severity", pd.Series()) == "high").sum()))
    col4.metric("Avg risk", f"{df['score'].mean():.2f}")
else:
    for c in (col1, col2, col3, col4):
        c.metric("—", "—")

st.subheader("Verdicts over time")
if not df.empty and "severity" in df:
    df["ts"] = pd.to_datetime(df.get("verdict_id"), errors="coerce")
    fig = px.scatter(df, x="score", y="novelty", color="severity",
                     size="score", hover_data=["explanation"])
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent verdicts")
    st.dataframe(df[["verdict_id", "severity", "score", "novelty", "explanation"]]
                 .tail(20), use_container_width=True)

    st.subheader("Modality attribution")
    if "modality_attribution" in df:
        rows = []
        for attr in df["modality_attribution"].dropna():
            if isinstance(attr, dict):
                rows.append(attr)
        if rows:
            attr_df = pd.DataFrame(rows).fillna(0).mean().sort_values()
            st.bar_chart(attr_df)

# --- vault ---
st.subheader("💾 Immutable recovery vault")
try:
    pts = httpx.get(f"{API}/vault/points", timeout=5).json()
    st.write(f"**{len(pts)}** recovery points")
    if pts:
        st.dataframe(pd.DataFrame(pts).tail(10), use_container_width=True)
    if st.button("📸 Create new snapshot"):
        r = httpx.post(f"{API}/vault/snapshot", params={"label": "manual-ui"}, timeout=10)
        st.success(r.json())
except Exception as e:
    st.warning(f"Vault unavailable: {e}")

# --- inject test event ---
st.subheader("🧪 Inject test event")
with st.form("inject"):
    modality = st.selectbox("Modality", ["network", "payload", "log", "identity", "threat_intel"])
    src = st.text_input("src", "10.0.1.13")
    dst = st.text_input("dst", "10.0.2.15")
    if st.form_submit_button("Send"):
        r = httpx.post(f"{API}/events", json={
            "source": "dashboard", "modality": modality,
            "payload": {"src": src, "dst": dst, "port": 443, "bytes": 9000},
        }, timeout=15)
        st.json(r.json())
