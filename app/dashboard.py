import pandas as pd
import plotly.express as px
import streamlit as st

from src.database import get_engine


@st.cache_data(ttl=300)
def load_data():
    engine = get_engine()
    weather = pd.read_sql("SELECT * FROM weather", engine)
    air = pd.read_sql("SELECT * FROM air_quality", engine)
    return weather, air


def render_dashboard():
    weather, air = load_data()

    # ---- Sidebar filters ----
    st.sidebar.header("Filters")
    cities = sorted(weather["city"].unique())
    selected = st.sidebar.multiselect("Cities", cities, default=cities)
    include_forecast = st.sidebar.checkbox("Include forecast hours", value=False)

    w = weather[weather["city"].isin(selected)]
    a = air[air["city"].isin(selected)]
    if not include_forecast:
        w = w[w["is_forecast"] == 0]
        a = a[a["is_forecast"] == 0]

    if w.empty or a.empty:
        st.warning("No data for this selection.")
        return

    # ---- KPI cards ----
    c1, c2, c3 = st.columns(3)
    c1.metric("Avg temperature", f"{w['temperature_2m'].mean():.1f} °C")
    c2.metric("Avg AQI", f"{a['us_aqi'].mean():.0f}")
    c3.metric("Max PM2.5", f"{a['pm2_5'].max():.0f} µg/m³")

    # ---- Charts ----
    st.subheader("Temperature over time")
    st.plotly_chart(
        px.line(w, x="timestamp", y="temperature_2m", color="city"),
        width="stretch",
    )

    st.subheader("Air quality (US AQI) over time")
    st.plotly_chart(
        px.line(a, x="timestamp", y="us_aqi", color="city"),
        use_container_width=True,
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Average AQI by city")
        avg_aqi = a.groupby("city", as_index=False)["us_aqi"].mean()
        st.plotly_chart(
            px.bar(avg_aqi, x="city", y="us_aqi", color="city"),
            use_container_width=True,
        )
    with right:
        st.subheader("Temperature vs AQI")
        merged = w.merge(
            a[["city", "timestamp", "us_aqi"]], on=["city", "timestamp"]
        )
        st.plotly_chart(
            px.scatter(merged, x="temperature_2m", y="us_aqi", color="city"),
            use_container_width=True,
        )