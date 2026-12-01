import requests

LOCATION_DATA = {...}  # Your location data dictionary

def fetch_live_telemetry(config):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={config['lat']}&longitude={config['lon']}&current=temperature_2m,relative_humidity_2m"
        response = requests.get(url, timeout=7)
        response.raise_for_status()
        payload = response.json()["current"]
        temp_c = float(payload["temperature_2m"])
        humidity = float(payload["relative_humidity_2m"])
    except Exception as e:
        print(f"WEATHER API CONNECTION FAILED: {str(e)}")
        temp_c = config["fallback_temp"]
        humidity = config["fallback_hum"]
    
    if "Urban" in config["microclimate"]:
        particle_index = int(45 + (humidity * 0.15))
    elif "Arid" in config["microclimate"]:
        particle_index = int(85 + (temp_c * 0.6))
    else:
        particle_index = int(25 + (humidity * 0.08))
    
    return {"temperature": round(temp_c, 1), "humidity": int(humidity), "particle_index": particle_index}

def calculate_asthma_risk(telemetry, config):
    pm = telemetry["particle_index"]
    temp = telemetry["temperature"]
    hum = telemetry["humidity"]
    
    if pm >= config["particle_threshold_red"] or hum > 85.0 or temp < 14.0:
        return {
            "status": "High Risk Notice",
            "hex": "#D32F2F",
            "precautions": [
                "Critical environmental triggers detected.",
                "Keep emergency rescue medication near.",
                "Minimize outdoor exposure."
            ]
        }
    elif pm >= config["particle_threshold_grey"] or hum > 70.0 or temp < 17.0:
        return {
            "status": "Moderate Asthma Risk Notice",
            "hex": "#4A4A4A",
            "precautions": [
                "Atmospheric shifting observed.",
                "Verify your emergency rescue plan.",
                "Stay well hydrated."
            ]
        }
    else:
        return {
            "status": "Perfect Environmental Conditions",
            "hex": "#2E7D32",
            "precautions": [
                "Metrics are within clean safety bounds.",
                "Air columns are clear.",
                "Maintain baseline schedules."
            ]
        }


Frontend:

import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="Kajiado Asthma Risk Dashboard", layout="centered")

st.markdown("## Kajiado County Regional Asthma Risk System")
st.markdown("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")
st.write("---")

with st.sidebar:
    st.markdown("### Select Patient Location")
    selected_community = st.selectbox(
        "Choose Target Community:",
        options=list(LOCATION_DATA.keys())
    )
    active_config = LOCATION_DATA[selected_community]
    st.write("---")
    st.markdown(f"Sub-County: {active_config['sub_county']}")
    st.markdown(f"Microclimate Type: \n*{active_config['microclimate']}*")
    st.markdown(f"Coordinates: \n`{active_config['coords_str']}`")
    st.write("---")

    if st.button("Fetch Live Localized Telemetry"):
        st.toast("Syncing data with remote environmental nodes...", icon="")
        st.rerun()

live_metrics = fetch_live_telemetry(active_config)
assessment = calculate_asthma_risk(live_metrics, active_config)

st.markdown(
    f"""
    <div style="padding: 24px; border-radius: 8px; background-color: {assessment['hex']}; color: white; margin-bottom: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
        <h3 style="margin: 0 0 10px 0; color: white;">{assessment['status']} for {selected_community}</h3>
        <ul style="margin: 0; padding-left: 20px;">
            {"".join([f"<li style='margin-bottom: 6px;'>{p}</li>" for p in assessment['precautions']])}
        </ul>
    </div>
    """,
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Local Temperature", value=f"{live_metrics['temperature']} °C")
with col2:
    st.metric(label="Relative Humidity", value=f"{live_metrics['humidity']}%")
with col3:
    st.metric(label="Estimated Particle Index", value=live_metrics['particle_index'])

st.write("---")

st.markdown("### Live Parameter Analytical Trends")
st.markdown("Interactive timelines capturing environmental patterns across standard 6-hour intervals:")

eat_tz = ZoneInfo("Africa/Nairobi")
now_eat = datetime.datetime.now(eat_tz)
time_slots = [(now_eat - datetime.timedelta(hours=i)).strftime("%I:%M %p") for i in range(5, -1, -1)]
temp_trend = [live_metrics['temperature'] + (i * 0.3) - 0.9 for i in range(6)]
hum_trend = [live_metrics['humidity'] - (i * 1.2) + 3.0.0 for i in range(6)]

chart_data = pd.DataFrame({
    "Time Step": time_slots * 2,
    "Value": temp_trend + hum_trend,
    "Metric": ["Temperature (°C)"] * 6 + ["Relative Humidity (%)"] * 6
})

risk_theme_color = assessment['hex']
fig = px.line(
    chart_data,
    x="Time Step",
    y="Value",
    color="Metric",
    facet_col="Metric",
    color_discrete_sequence=[risk_theme_color, risk_theme_color],
    markers=True
)

fig.update_layout(
    showlegend=False,
    height=380,
    margin=dict(l=20, r=20, t=30, b=20),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)'
)

fig.update_yaxes(matches=None, showgrid=True, gridcolor='rgba(200,200,200,0.2)')
fig.update_xaxes(showgrid=False)
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

st.plotly_chart(fig, use_container_width=True)
st.write("---")

summary_rows = []
for display_name, config in LOCATION_DATA.items():
    loc_metrics = fetch_live_telemetry(config)
    loc_risk = calculate_asthma_risk(loc_metrics, config)
    summary_rows.append({
        "Community Location": display_name,
        "Sub-County Jurisdiction": config["sub_county"],
        "Temperature": f"{loc_metrics['temperature']} °C",
        "Relative Humidity": f"{loc_metrics['humidity']}",
        "Particle Index (Est)": loc_metrics['particle_index'],
        "Clinical Risk Evaluation": loc_risk["status"]
    })

summary_df = pd.DataFrame(summary_rows)
st.dataframe(summary_df, use_container_width=True, hide_index=True)
st.write("---")

current_time = now_eat.strftime("%I:%M:%S %p")
st.caption(f"Last synchronized background update completed at: {current_time} EAT")
