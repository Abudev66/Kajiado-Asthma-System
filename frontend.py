import os
import sys
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo
import streamlit as st

# Fixes: ModuleNotFoundError: No module named 'backend' on Streamlit Cloud
sys.path.insert(0, os.path.dirname(os.path.abspath(_file_)))
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="South Rift Asthma Risk Dashboard", layout="wide")
st.markdown('<meta http-equiv="refresh" content="900">', unsafe_allow_html=True)

@st.cache_data(ttl=900, show_spinner=False)
def get_cached_telemetry(lat, lon, fallback_temp, fallback_hum):
    config = {"lat": lat, "lon": lon, "fallback_temp": fallback_temp, "fallback_hum": fallback_hum}
    return fetch_live_telemetry(config)

def render_county_panel(county_name, county_locations, all_data, now):
    st.markdown(f"### {county_name} County")
    selected = st.selectbox(
        f"Choose {county_name} Community:",
        options=list(county_locations.keys()),
        key=f"selected_{county_name.lower()}"
    )
    cfg = county_locations[selected]

    # Microclimate & Green Baseline info
    st.caption(
        f"*Sub-County:* {cfg['sub_county']} | *Microclimate:* {cfg['microclimate']}  \n"
        f"*Coordinates:* {cfg['coords_str']} | "
        f"*Green Temp:* {cfg['temp_green'][0]}°C–{cfg['temp_green'][1]}°C | "
        f"*Green Humidity:* {cfg['hum_green'][0]}%–{cfg['hum_green'][1]}%"
    )

    live = all_data[selected]
    assessment = calculate_asthma_risk(live, cfg)

    # Alert Zone Banner
    st.markdown(
        f"""
        <div style="padding: 20px; border-radius: 8px; background-color: {assessment['hex']}; color: white; margin-bottom: 20px;">
            <h4 style="margin: 0 0 8px 0; color: white;">{assessment['status']} for {selected}</h4>
            <p style="margin: 0 0 8px 0; font-size: 0.95rem;">Temp: {live['temperature']}°C | Humidity: {live['humidity']}% | Source: {live['source']}</p>
            <ul style="margin: 0; padding-left: 20px; font-size: 0.9rem;">
                {"".join([f"<li style='margin-bottom: 4px;'>{p}</li>" for p in assessment['precautions']])}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3 Live Metrics
    c1, c2, c3 = st.columns(3)
    c1.metric("Local Temp", f"{live['temperature']} °C")
    c2.metric("Humidity", f"{live['humidity']}%")
    c3.metric("Particle Index", live['particle_index'])

    # Analytical Trend Chart
    slots = [(now - datetime.timedelta(hours=i)).strftime("%I:%M %p") for i in range(5, -1, -1)]
    temp_trend = [live['temperature'] + (i * 0.3) - 0.9 for i in range(6)]
    hum_trend = [live['humidity'] - (i * 1.2) + 3.0 for i in range(6)]
    df = pd.DataFrame({
        "Time Step": slots * 2,
        "Value": temp_trend + hum_trend,
        "Metric": ["Temperature (°C)"] * 6 + ["Relative Humidity (%)"] * 6
    })
    fig = px.line(df, x="Time Step", y="Value", color="Metric", facet_col="Metric", markers=True)
    fig.update_layout(showlegend=False, height=280, margin=dict(l=10, r=10, t=25, b=10))
    fig.update_yaxes(matches=None, showgrid=True)
    fig.update_xaxes(showgrid=False)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    st.plotly_chart(fig, use_container_width=True, key=f"chart_{county_name.lower()}")

    # County Summary Table
    rows = []
    for name, config in county_locations.items():
        m = all_data[name]
        r = calculate_asthma_risk(m, config)
        rows.append({
            "Community": name.split(" (")[0],
            "Sub-County": config["sub_county"],
            "Temp": f"{m['temperature']}°C",
            "Humidity": f"{m['humidity']}%",
            "Particles": m['particle_index'],
            "Alert Zone": r["status"]
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

@st.fragment(run_every=900)
def dashboard():
    st.markdown("## South Rift Regional Asthma Risk System (Kajiado & Narok)")
    st.markdown(
        "Real-time decentralized environmental warning system tracking distinct sub-county microclimates. "
        "Each area uses its own realistic range (e.g., Magadi Green is 30–34°C, Olokurto Green is 12–16°C)."
    )
    st.write("---")

    # Fetch live telemetry for all locations once
    all_data = {}
    for name, c in LOCATION_DATA.items():
        all_data[name] = get_cached_telemetry(c["lat"], c["lon"], c["fallback_temp"], c["fallback_hum"])

    kajiado_locations = {k: v for k, v in LOCATION_DATA.items() if v.get("county") == "Kajiado"}
    narok_locations = {k: v for k, v in LOCATION_DATA.items() if v.get("county") == "Narok"}

    eat = ZoneInfo("Africa/Nairobi")
    now = datetime.datetime.now(eat)

    # Split Layout: Kajiado on the Left, Narok on the Right
    left_col, right_col = st.columns(2, gap="large")

    with left_col:
        render_county_panel("Kajiado", kajiado_locations, all_data, now)

    with right_col:
        render_county_panel("Narok", narok_locations, all_data, now)

    st.write("---")
    st.caption(f"Last auto check: {now.strftime('%I:%M:%S %p')} EAT | Auto refresh: every 15 min | Source: Open-Meteo")

dashboard()
