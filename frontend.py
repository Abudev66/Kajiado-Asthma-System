import streamlit as st
import datetime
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
    st.markdown(f"*Sub-County:* {active_config['sub_county']}")
    st.markdown(f"*Microclimate Type:* \n*{active_config['microclimate']}*")
    st.markdown(f"*Coordinates:* \n`{active_config['coords_str']}`")
    st.write("---")

# This isolated code block updates automatically every 15 minutes (900 seconds)
@st.fragment(run_every=900)
def render_dynamic_telemetry_grid(config, community_name):
    live_metrics = fetch_live_telemetry(config)
    assessment = calculate_asthma_risk(live_metrics, config)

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
            <h3 style="margin: 0 0 10px 0; color: white;">⚠️ {assessment['status']} for {community_name.split(' (')}</h3>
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
    current_time = datetime.datetime.now().strftime("%I:%M:%S %p")
    st.caption(f"🔄 Automated loop active. Last synchronized background update completed at: {current_time} EAT")

# Execute our isolated automatic refreshing component block
render_dynamic_telemetry_grid(active_config, selected_community)
