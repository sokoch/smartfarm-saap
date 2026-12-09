"""Streamlit dashboard. Presentation layer only — no business logic."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.application.analytics_service import RuleBasedRecommendationEngine
from src.application.ingestion_service import IngestionService
from src.application.user_service import UserService
from src.domain.user import User
from src.infrastructure.data_sources import (
    ManualEntrySource,
    SoilSensorSource,
    WeatherAPISource,
)
from src.infrastructure.notifications import FileNotificationService

st.set_page_config(page_title="SAAP Dashboard", layout="wide")


@st.cache_resource
def get_services():
    ingestion = IngestionService()
    ingestion.register(WeatherAPISource("data/weather_fixture.json"))
    ingestion.register(SoilSensorSource())
    manual = ManualEntrySource()
    ingestion.register(manual)
    engine = RuleBasedRecommendationEngine("config/rules.json")
    notifier = FileNotificationService("alerts.log")
    user_svc = UserService()
    try:
        user_svc.register("admin", "admin@saap.local", "admin123", role="administrator")
    except ValueError:
        pass
    return ingestion, engine, notifier, manual, user_svc


ingestion, engine, notifier, manual, user_svc = get_services()

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if st.session_state.current_user is None:
    st.title("SAAP Dashboard")
    st.caption("Data-driven decision support for small-scale farmers in Uganda")
    st.subheader("Sign in")
    with st.form("login_form"):
        username = st.text_input("Username", value="admin")
        password = st.text_input("Password", type="password", value="admin123")
        submitted = st.form_submit_button("Login", type="primary")
    if submitted:
        user = user_svc.login(username, password)
        if user is None:
            st.error("Invalid username or password")
        else:
            st.session_state.current_user = user
            st.success(f"Welcome, {user.username} ({user.role})")
            st.rerun()
    st.info("Default admin account: **admin / admin123**")
    st.stop()

user = st.session_state.current_user

head_col1, head_col2 = st.columns([4, 1])
with head_col1:
    st.title("SAAP Dashboard")
    st.caption(f"Signed in as **{user.username}** ({user.role})")
with head_col2:
    if st.button("Logout"):
        st.session_state.current_user = None
        st.rerun()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Manual Reading")
    metric = st.selectbox("Metric", ["soil_moisture", "temperature", "humidity"])
    value = st.number_input("Value", min_value=0.0, max_value=100.0, value=25.0)
    if st.button("Submit reading"):
        manual.add_reading(metric, value)
        st.success(f"Queued {metric} = {value}")

with col2:
    st.subheader("Run Pipeline")
    if st.button("Fetch & Analyse", type="primary"):
        if not user.has_permission("submit_reading"):
            st.error("You do not have permission to run the pipeline.")
        else:
            readings = ingestion.collect_all()
            st.session_state.history = st.session_state.get("history", []) + readings
            recs = engine.recommend(readings)
            for r in recs:
                notifier.send("farmer@example.com", r["category"].upper(), r["message"])
            st.session_state.last_recs = recs
            st.success(f"Collected {len(readings)} readings, {len(recs)} alerts")

if "history" not in st.session_state:
    st.session_state.history = []
if "last_recs" not in st.session_state:
    st.session_state.last_recs = []

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.subheader("Recent Readings")
    st.dataframe(df.tail(20), width="stretch")

    st.subheader("Soil Moisture Trend")
    soil = df[df["metric"] == "soil_moisture"]
    if not soil.empty:
        fig, ax = plt.subplots(figsize=(10, 3.5))
        ax.plot(range(len(soil)), soil["value"], marker="o", color="green", label="Soil moisture")
        ax.axhline(20, color="red", linestyle="--", label="Critical")
        ax.axhline(30, color="orange", linestyle="--", label="Low")
        ax.set_ylabel("Soil moisture (%)")
        ax.set_xlabel("Reading #")
        ax.legend(loc="upper right")
        ax.grid(alpha=0.3)
        st.pyplot(fig)

    st.subheader("Temperature and Humidity")
    env = df[df["metric"].isin(["temperature", "humidity"])]
    if not env.empty:
        fig2, ax2 = plt.subplots(figsize=(10, 3.5))
        for name, color in [("temperature", "tomato"), ("humidity", "steelblue")]:
            sub = env[env["metric"] == name]
            if not sub.empty:
                ax2.plot(range(len(sub)), sub["value"], marker="o", label=name, color=color)
        ax2.set_ylabel("Value")
        ax2.set_xlabel("Reading #")
        ax2.legend()
        ax2.grid(alpha=0.3)
        st.pyplot(fig2)

if st.session_state.last_recs:
    st.subheader("Alerts")
    for r in st.session_state.last_recs:
        if r["severity"] == "critical":
            st.error(f"**{r['category'].title()}** — {r['message']}")
        else:
            st.warning(f"**{r['category'].title()}** — {r['message']}")
