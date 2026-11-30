import streamlit as st
import datetime
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

# Base layout setup frame
st.set_page_config(page_title="Kajiado Asthma Risk System", layout="centered")

st.markdown("## 🏥 Kajiado County Regional Asthma Risk System")
st.markdown("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")
st.write("---")

# Sidebar Configuration Layout Box
with st.sidebar:
    st.markdown("### 📍 Select Patient Location")
    
    selected_community = st.selectbox(
        "Choose Target Community:",
        options=list(LOCATION_DATA.keys())
    )
    
    active_config = LOCATION_DATA[selected_community]
    st.write("---")
    
    st.markdown(f"*Sub-County:* {active_config['sub_county']}")
    st.markdown(f"*Microclimate Type:* \n*{active_config['microclimate']}*")
    st.markdown(f"*Coordinates:* \n`{active_config['coords_str']}`")
    st.write("---")
    
    if st.button("🔄 Fetch Live Localized Telemetry"):
        st.success("Telemetry pipeline synced.")

# Execute backend computational tasks
live_metrics = fetch_live_telemetry(selected_community)
assessment = calculate_asthma_risk(live_metrics, active_config)

# Frontend Risk Banner Card Display with Dynamic Color Background
st.markdown(
    f"""
    <div style="
        padding: 24px; 
        border-radius: 8px; 
        background-color: {assessment['hex']}; 
        color: white; 
        margin-bottom: 25px;">
        <h3 style="margin: 0 0 10px 0; color: white;">⚠️ {assessment['status']} for {selected_community.split(' (')[0]}</h3>
        <ul style="margin: 0; padding-left: 20px;">
            {"".join([f"<li style='margin-bottom: 6px;'>{p}</li>" for p in assessment['precautions']])}
        </ul>
    </div>
    """, 
    unsafe_allow_html=True
)

# Metric Grid Layout
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Local Temperature", value=f"{live_metrics['temperature']} °C")
with col2:
    st.metric(label="Relative Humidity", value=f"{live_metrics['humidity']}%")
with col3:
    st.metric(label="Estimated Particle Index", value=live_metrics['particle_index'])

st.write("---")
current_time = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")
st.caption(f"Displaying live synchronized cached snapshot updates. Sync Time: {current_time} EAT")
