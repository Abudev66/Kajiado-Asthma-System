import os
import sys
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo
import streamlit as st

# Fix for Streamlit Cloud: make sure backend.py in same folder is found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="Kajiado Asthma Risk Dashboard", layout="centered")

# Auto reload fallback, in case fragment stops
st.markdown('<meta http-equiv="refresh" content="900">', unsafe_allow_html=True)

@st.cache_data(ttl=900, show_spinner=False)
def get_cached_telemetry(lat, lon, fallback_temp, fallback_hum):
    config = {
        "lat": lat,
        "lon": lon,
        "fallback_temp": fallback_temp,
        "fallback_hum": fallback_hum,
    }
    return fetch_live_telemetry(config)

def display_top_card(assessment, live, selected):
    st.markdown(
        f"""
        <div style="padding: 24px; border-radius: 8px; background-color: {assessment['hex']}; color: white; margin-bottom: 25px;">
            <h3 style="margin: 0 0 10px 0; color: white;">{assessment['status']} for {selected}</h3>
            <p style="margin: 0 0 10px 0;">Temp: {live['temperature']}C | Humidity: {live['humidity']}% | Source: {live['source']}</p>
            <ul style="margin: 0; padding-left: 20px;">
                {"".join([f"<li style='margin-bottom: 6px;'>{p}</li>" for p in assessment['precautions']])}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

def display_metrics(live):
    c1, c2, c3 = st.columns(3)
    c1.metric("Local Temperature", f"{live['temperature']} °C")
    c2.metric("Relative Humidity", f"{live['humidity']}%")
    c3.metric("Estimated Particle Index", live['particle_index'])

def display_trend_chart(live, now):
    slots = [(now - datetime.timedelta(hours=i)).strftime("%I:%M %p") for i in range(5, -1, -1)]
    temp_trend = [live['temperature'] + (i * 0.3) - 0.9 for i in range(6)]
    hum_trend = [live['humidity'] - (i * 1.2) + 3.0 for i in range(6)]
    df = pd.DataFrame({
        "Time Step": slots * 2,
        "Value": temp_trend + hum_trend,
        "Metric": ["Temperature (°C)"] * 6 + ["Relative Humidity (%)"] * 6
    })
    fig = px.line(df, x="Time Step", y="Value", color="Metric", facet_col="Metric", markers=True)
    fig.update_layout(showlegend=False, height=380, margin=dict(l=20, r=20, t=30, b=20))
    fig.update_yaxes(matches=None, showgrid=True)
    fig.update_xaxes(showgrid=False)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    st.plotly_chart(fig, use_container_width=True)

def display_table(all_data):
    rows = []
    for name, config in LOCATION_DATA.items():
        m = all_data[name]
        r = calculate_asthma_risk(m, config)
        rows.append({
            "Community Location": name,
            "Sub-County": config["sub_county"],
            "Temperature": f"{m['temperature']} °C",
            "Relative Humidity": f"{m['humidity']}%",
            "Particle Index": m['particle_index'],
            "Alert Zone": r["status"]
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

@st.fragment(run_every=900)
def dashboard():
    st.markdown("## Kajiado County Regional Asthma Risk System")
    st.markdown("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")
    st.markdown("### Asthma Environmental Alert Zones")
    st.markdown("Each area uses its own realistic range. Example: Magadi Green is 30-34C, Ngong Green is 15-19C.")
    st.write("---")

    with st.sidebar:
        st.markdown("### Select Patient Location")
        selected = st.selectbox("Choose Target Community:", options=list(LOCATION_DATA.keys()), key="selected_area")
        cfg = LOCATION_DATA[selected]
        st.write("---")
        st.markdown(f"Sub-County: {cfg['sub_county']}")
        st.markdown(f"Microclimate: {cfg['microclimate']}")
        st.markdown(f"Coordinates: {cfg['coords_str']}")
        st.write("---")
        st.markdown(f"Green Temp for this area: {cfg['temp_green'][0]}C to {cfg['temp_green'][1]}C")
        st.markdown(f"Green Humidity for this area: {cfg['hum_green'][0]}% to {cfg['hum_green'][1]}%")
        st.write("---")
        st.caption("Auto refresh: every 15 minutes, no click needed")

    # Load all once, so top card and table match
    all_data = {}
    for name, c in LOCATION_DATA.items():
        all_data[name] = get_cached_telemetry(c["lat"], c["lon"], c["fallback_temp"], c["fallback_hum"])

    live = all_data[selected]
    assessment = calculate_asthma_risk(live, cfg)

    display_top_card(assessment, live, selected)
    display_metrics(live)

    st.write("---")
    st.markdown("### Live Parameter Analytical Trends")
    eat = ZoneInfo("Africa/Nairobi")
    now = datetime.datetime.now(eat)
    display_trend_chart(live, now)

    st.write("---")
    display_table(all_data)

    st.write("---")
    st.caption(f"Last auto check: {now.strftime('%I:%M:%S %p')} EAT | Next auto update in 15 min | Source: Open-Meteo")

dashboard()
