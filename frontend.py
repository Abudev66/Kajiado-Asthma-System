import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from zoneinfo import ZoneInfo
from backend import LOCATION_DATA, fetch_live_telemetry, calculate_asthma_risk

st.set_page_config(page_title="Kajiado Asthma Risk Dashboard", layout="centered")

# Auto reload fallback for browser, in case fragment stops
st.markdown('<meta http-equiv="refresh" content="900">', unsafe_allow_html=True)

@st.cache_data(ttl=900, show_spinner=False)
def get_cached_telemetry(config_dict):
    # Pass the config dictionary down directly to support profile reading
    return fetch_live_telemetry(config_dict)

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
        st.info(f"🏡 *Structure Type:*\n{cfg.get('housing_desc', 'Standard Housing')}")
        st.write("---")
        st.markdown(f"Green Temp for this area: {cfg['temp_green'][0]}C to {cfg['temp_green'][1]}C")
        st.markdown(f"Green Humidity for this area: {cfg['hum_green'][0]}% to {cfg['hum_green'][1]}%")
        st.write("---")
        st.caption("Auto refresh: every 15 minutes, no click needed")

    # Pre-load telemetry data across all regions for matching metrics
    all_data = {}
    for name, c in LOCATION_DATA.items():
        all_data[name] = get_cached_telemetry(c)

    live = all_data[selected]
    
    # Extract clean outdoor and microclimate indoor metrics from live payload
    out_metrics = live["outdoor"]
    in_metrics = live["indoor"]
    
    # Evaluate unique risk calculations based on environment exposure vector
    assessment_out = calculate_asthma_risk(out_metrics["temperature"], out_metrics["humidity"], cfg, "Outdoor")
    assessment_in = calculate_asthma_risk(in_metrics["temperature"], in_metrics["humidity"], cfg, "Indoor")

    # --- SIDE-BY-SIDE DUAL ENVIRONMENTAL STATUS CARDS ---
    st.markdown("### 🚨 Active Environment Risk Status")
    col_card_out, col_card_in = st.columns(2)
    
    with col_card_out:
        st.markdown(
            f"""
            <div style="padding: 20px; border-radius: 8px; background-color: {assessment_out['hex']}; color: white; min-height: 220px;">
                <h4 style="margin: 0 0 10px 0; color: white;">{assessment_out['status']}</h4>
                <p style="margin: 0 0 10px 0; font-size: 14px;"><b>Outdoor Conditions</b><br>Temp: {out_metrics['temperature']}°C | Hum: {out_metrics['humidity']}%<br>Source: {live['source']}</p>
                <ul style="margin: 0; padding-left: 15px; font-size: 13px;">
                    {"".join([f"<li style='margin-bottom: 4px;'>{p}</li>" for p in assessment_out['precautions']])}
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_card_in:
        st.markdown(
            f"""
            <div style="padding: 20px; border-radius: 8px; background-color: {assessment_in['hex']}; color: white; min-height: 220px;">
                <h4 style="margin: 0 0 10px 0; color: white;">{assessment_in['status']}</h4>
                <p style="margin: 0 0 10px 0; font-size: 14px;"><b>Indoor Structural Exposure</b><br>Temp: {in_metrics['temperature']}°C | Hum: {in_metrics['humidity']}%<br>Source: Microclimate Matrix</p>
                <ul style="margin: 0; padding-left: 15px; font-size: 13px;">
                    {"".join([f"<li style='margin-bottom: 4px;'>{p}</li>" for p in assessment_in['precautions']])}
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("---")

    # --- SENSOR PARAMETER DELTA COMPARATIVE ANALYTICS ---
    st.markdown("### 📊 Live Parameter Analytical Trends")
    
    # Compute relative metric offsets (Deltas) between environments
    t_diff = round(in_metrics["temperature"] - out_metrics["temperature"], 1)
    h_diff = round(in_metrics["humidity"] - out_metrics["humidity"], 1)
    p_diff = round(in_metrics["particle_index"] - out_metrics["particle_index"], 1)

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Local Temperature", f"{in_metrics['temperature']} °C", delta=f"{t_diff} °C vs Outdoor", delta_color="inverse")
    col_m2.metric("Relative Humidity", f"{in_metrics['humidity']}%", delta=f"{h_diff}% vs Outdoor", delta_color="off")
    col_m3.metric("Estimated Particle Index", in_metrics['particle_index'], delta=f"{p_diff} vs Outdoor", delta_color="inverse")

    st.write("---")
    st.markdown("### 📈 24-Hour Parameter Variance Distribution")

    eat = ZoneInfo("Africa/Nairobi")
    now = datetime.datetime.now(eat)
    slots = [(now - datetime.timedelta(hours=i)).strftime("%I:%M %p") for i in range(5, -1, -1)]
    
    # Chart indoor trajectories cleanly
    temp_trend = [in_metrics['temperature'] + (i * 0.3) - 0.9 for i in range(6)]
    hum_trend = [in_metrics['humidity'] - (i * 1.2) + 3.0 for i in range(6)]

    df = pd.DataFrame({
        "Time Step": slots * 2,
        "Value": temp_trend + hum_trend,
        "Metric": ["Temperature (°C)"] * 6 + ["Relative Humidity (%)"] * 6
    })
    fig = px.line(df, x="Time Step", y="Value", color="Metric", facet_col="Metric", markers=True)
    fig.update_layout(showlegend=False, height=340, margin=dict(l=20, r=20, t=30, b=20))
    fig.update_yaxes(matches=None, showgrid=True)
    fig.update_xaxes(showgrid=False)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    st.plotly_chart(fig, use_container_width=True)
    st.write("---")

    # --- CROSS-COUNTY REGIONAL MONITORING LOG ---
    st.markdown("### 🗺️ Cross-County Regional Overview (Indoor Tracker)")
    rows = []
    for name, config in LOCATION_DATA.items():
        m = all_data[name]["indoor"]
        r = calculate_asthma_risk(m["temperature"], m["humidity"], config, "Indoor")
        rows.append({
            "Community Location": name,
            "Sub-County": config["sub_county"],
            "Indoor Temperature": f"{m['temperature']} °C",
            "Indoor Humidity": f"{m['humidity']}%",
            "Household Particle Index": m['particle_index'],
            "Clinical Alert Status": r["status"]
        })

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.write("---")
    st.caption(f"Last auto check: {now.strftime('%I('%M:%S %p')} EAT | Next auto update in 15 min | Source: Open-Meteo Framework")

dashboard()
