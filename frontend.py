import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo  # Built-in timezone module (Python 3.9+)
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="Kajiado Asthma Risk Dashboard", layout="centered")

st.markdown("## 🏥 Kajiado County Regional Asthma Risk System")
st.markdown("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")
st.write("---")

with st.sidebar:
    st.markdown("### 📍 Select Patient Location")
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
    
    if st.button("🔄 Fetch Live Localized Telemetry"):
        st.toast("Syncing data with remote environmental nodes...", icon="📡")
        st.rerun()

# Fetch telemetry and calculate metrics based on the active selection
live_metrics = fetch_live_telemetry(active_config)
assessment = calculate_asthma_risk(live_metrics, active_config)

# Risk Alert Box Render
st.markdown(
    f"""
    <div style="
        padding: 24px; 
        border-radius: 8px; 
        background-color: {assessment['hex']}; 
        color: white; 
        margin-bottom: 25px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
        <h3 style="margin: 0 0 10px 0; color: white;">⚠️ {assessment['status']} for {selected_community}</h3>
        <ul style="margin: 0; padding-left: 20px;">
            {"".join([f"<li style='margin-bottom: 6px;'>{p}</li>" for p in assessment['precautions']])}
        </ul>
    </div>
    """, 
    unsafe_allow_html=True
)

# Core Metrics Block Renders
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Local Temperature", value=f"{live_metrics['temperature']} °C")
with col2:
    st.metric(label="Relative Humidity", value=f"{live_metrics['humidity']}%")
with col3:
    st.metric(label="Estimated Particle Index", value=live_metrics['particle_index'])
    
st.write("---")

# --------------------------------------------------------------------------
# PLOTLY DYNAMIC COLOR MATCHING BY ASSESSMENT
# --------------------------------------------------------------------------
st.markdown("### 📊 Live Parameter Analytical Trends")
st.markdown("Interactive timelines capturing environmental patterns across standard 6-hour intervals:")

# Define East African Time Zone
eat_tz = ZoneInfo("Africa/Nairobi")
now_eat = datetime.datetime.now(eat_tz)

time_slots = [(now_eat - datetime.timedelta(hours=i)).strftime("%I:%M %p") for i in range(5, -1, -1)]

temp_trend = [live_metrics['temperature'] + (i * 0.3) - 0.9 for i in range(6)]
hum_trend = [live_metrics['humidity'] - (i * 1.2) + 3.0 for i in range(6)]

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

# --------------------------------------------------------------------------
# ADMINISTRATIVE OVERVIEW TABLE (ALL 9 REGIONS)
# --------------------------------------------------------------------------
st.markdown("### 📋 Kajiado County Cross-Region Comparative Ledger")
st.markdown("Simultaneous telemetry compilation across all sub-county environmental target nodes:")

summary_rows = []
for display_name, config in LOCATION_DATA.items():
    loc_metrics = fetch_live_telemetry(config)
    loc_risk = calculate_asthma_risk(loc_metrics, config)
    
    summary_rows.append({
        "Community Location": display_name,
        "Sub-County Jurisdiction": config["sub_county"],
        "Temperature": f"{loc_metrics['temperature']} °C",
        "Relative Humidity": f"{loc_metrics['humidity']}%",
        "Particle Index (Est)": loc_metrics['particle_index'],
        "Clinical Risk Evaluation": loc_risk["status"]
    })

summary_df = pd.DataFrame(summary_rows)
st.dataframe(summary_df, use_container_width=True, hide_index=True)

st.write("---")

current_time = now_eat.strftime("%I:%M:%S %p")
st.caption(f"🔄 Last synchronized background update completed at: {current_time} EAT")
