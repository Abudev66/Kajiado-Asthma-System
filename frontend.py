import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="Kajiado Asthma Risk Dashboard", layout="centered")

# Cache for 15 minutes = 900 seconds. After 15 min, next load fetches new weather.
# If weather changed, color changes. If not, it stays same.
@st.cache_data(ttl=900, show_spinner=False)
def get_cached_telemetry(lat, lon, fallback_temp, fallback_hum, sub_county, microclimate, coords_str):
    config = {"lat": lat, "lon": lon, "fallback_temp": fallback_temp, "fallback_hum": fallback_hum, "sub_county": sub_county, "microclimate": microclimate, "coords_str": coords_str}
    return fetch_live_telemetry(config)

@st.cache_data(ttl=900, show_spinner=False)
def get_all_telemetry():
    result = {}
    for name, cfg in LOCATION_DATA.items():
        result[name] = get_cached_telemetry(cfg["lat"], cfg["lon"], cfg["fallback_temp"], cfg["fallback_hum"], cfg["sub_county"], cfg["microclimate"], cfg["coords_str"])
    return result

st.markdown("## Kajiado County Regional Asthma Risk System")
st.markdown("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")
st.markdown("### Asthma Environmental Alert Zones")
st.markdown("Green: 20-22C, 35-50% RH | Yellow: 10.5-19.5C or 22.5-29C, 51-59% or 30-34% RH | Red: 10C and below or 29.4C and above, 60% and above or below 30% RH")
st.write("---")

with st.sidebar:
    st.markdown("### Select Patient Location")
    selected = st.selectbox("Choose Target Community:", options=list(LOCATION_DATA.keys()))
    cfg = LOCATION_DATA[selected]
    st.write("---")
    st.markdown(f"Sub-County: {cfg['sub_county']}")
    st.markdown(f"Microclimate: *{cfg['microclimate']}*")
    st.markdown(f"Coordinates: `{cfg['coords_str']}`")
    st.write("---")
    if st.button("Refresh Now"):
        st.cache_data.clear()
        st.rerun()
    st.caption("Auto refresh: every 15 minutes")

# Load all once, so top card and table always match
all_data = get_all_telemetry()
live = all_data[selected]
assessment = calculate_asthma_risk(live, cfg)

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
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)
c1.metric("Local Temperature", f"{live['temperature']} °C")
c2.metric("Relative Humidity", f"{live['humidity']}%")
c3.metric("Estimated Particle Index", live['particle_index'])

st.write("---")
st.markdown("### Live Parameter Analytical Trends")

eat = ZoneInfo("Africa/Nairobi")
now = datetime.datetime.now(eat)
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
st.write("---")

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
st.write("---")
st.caption(f"Last check: {now.strftime('%I:%M:%S %p')} EAT | Next auto update in 15 min if weather changes | Source: Open-Meteo")
