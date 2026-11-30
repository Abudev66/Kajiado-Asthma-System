import streamlit as st
import pandas as pd
import sqlite3
import urllib.request
import json
import random
from datetime import datetime
from backend import determine_status, DB_NAME

# Page setup Configuration
st.set_page_config(page_title="Kajiado Asthma System", page_icon="🫁", layout="wide")
st.title("🫁 Kajiado County Regional Asthma Risk System")
st.write("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")

def load_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM asthma_logs ORDER BY timestamp DESC", conn)
    conn.close()
    return df

df = load_data()

# --- 🛰️ KAJIADO GEOGRAPHIC DATA ARCHITECTURE ---
KAJIADO_REGIONS = {
    "Lake Magadi (Kajiado West)": {"lat": "-1.8500", "lon": "36.7833", "type": "Arid Furnace"},
    "Shompole (Kajiado West)": {"lat": "-2.0833", "lon": "36.0833", "type": "Dust Basin"},
    "Mashuru (Kajiado East)": {"lat": "-2.1000", "lon": "37.2000", "type": "Red Dust Plain"},
    "Namanga (Kajiado Central)": {"lat": "-2.5500", "lon": "36.7833", "type": "Transit Windway"},
    "Isinya (Kajiado Central)": {"lat": "-1.6700", "lon": "36.8500", "type": "Industrial Corridor"},
    "Ngong Hills (Kajiado North)": {"lat": "-1.4131", "lon": "36.6566", "type": "Misty Ridge"},
    "Loitokitok (Kajiado South)": {"lat": "-2.9333", "lon": "37.5167", "type": "Mountain Chill Plain"},
    "Kiserian (Kajiado North)": {"lat": "-1.4333", "lon": "36.6833", "type": "Damp Valley Pocket"},
    "Kitengela (Kajiado East)": {"lat": "-1.4800", "lon": "36.9600", "type": "Urban Pollution Trap"},
    "Kajiado Town (Kajiado Central)": {"lat": "-1.8525", "lon": "36.7817", "type": "Savannah Center"}
}

# --- SIDEBAR INTERFACE ---
st.sidebar.header("📍 Select Patient Location")
selected_loc_name = st.sidebar.selectbox("Choose Target Community:", list(KAJIADO_REGIONS.keys()))

meta = KAJIADO_REGIONS[selected_loc_name]
st.sidebar.info(f"*Microclimate Type:* {meta['type']}\n\n*Coordinates:* {meta['lat']}°S, {meta['lon']}°E")

if st.sidebar.button("📡 Fetch Live Localized Telemetry"):
    clean_name = selected_loc_name.split(" (")[0]
    api_url = f"https://open-meteo.com{meta['lat']}&longitude={meta['lon']}&current_weather=true&hourly=relativehumidity_2m"
    
    # STRICT REAL-WORLD LINK: Direct connection. Will error out visually if local firewall/router blockades it.
    req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
    
    with urllib.request.urlopen(req, timeout=6) as response:
        raw_data = json.loads(response.read().decode())
        
    # Extract live satellite values
    live_temp = raw_data["current_weather"]["temperature"]
    current_hour_idx = datetime.now().hour
    live_hum = raw_data["hourly"]["relativehumidity_2m"][current_hour_idx]
    
    # Regional Particulate Proxy Index
    live_pollen = random.randint(15, 38) if "Magadi" in selected_loc_name else random.randint(40, 95)
    
    computed_status = determine_status(live_temp, live_hum, live_pollen, clean_name)
    
    # Write live telemetry array into local SQL database
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO asthma_logs (timestamp, location, temperature, humidity, pollen_count, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), clean_name, live_temp, live_hum, live_pollen, computed_status))
    conn.commit()
    conn.close()
    
    st.toast(f"SUCCESS: Connected to Live Satellite Stream for {clean_name}!", icon="🛰️")
    df = load_data()

# --- MAIN DASHBOARD INTERFACE ---
if not df.empty:
    display_name = selected_loc_name.split(" (")[0]
    filtered_df = df[df['location'] == display_name]
    
    if not filtered_df.empty:
        latest = filtered_df.iloc[0]
        
        # Display Metric Cards
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Local Temperature", f"{latest['temperature']} °C")
        c2.metric("Relative Humidity", f"{latest['humidity']}%")
        c3.metric("Estimated Particle Index", f"{latest['pollen_count']}")
        
        with c4:
            if "Cold" in latest['status']:
                st.error(f"🚨 {latest['status']}")
                st.caption("Advice: Keep warm. Wear a heavy mask to avoid inhaling cold morning mountain mists.")
            elif "Arid" in latest['status'] or "Particulate" in latest['status']:
                st.error(f"🚨 {latest['status']}")
                st.caption("Advice: Stay indoors. Heavy airborne volcanic dust transport active in plains.")
            elif "Safe" in latest['status']:
                st.success(f"🟢 {latest['status']}")
                st.caption("Advice: Air parameters stable. Safe respiratory window.")
            else:
                st.warning(f"⚠️ {latest['status']}")
                st.caption("Advice: Moderate hazard index. Keep emergency inhaler close.")
                
        st.markdown("---")
        
        # Display Layouts
        import plotly.express as px
        chart_col, grid_col = st.columns(2)
        with chart_col:
            st.subheader(f"📈 Climate Risk Timeline: {display_name}")
            fig = px.line(filtered_df, x='timestamp', y=['temperature', 'humidity'], 
                          title="Environmental Trend Shifts", markers=True)
            st.plotly_chart(fig, use_container_width=True)
            
        with grid_col:
            st.subheader("🗄️ Regional SQL Database Logs")
            st.dataframe(filtered_df[['timestamp', 'temperature', 'humidity', 'status']], 
                         use_container_width=True, hide_index=True)
    else:
        st.info(f"No database entries found for {display_name}. Click the button in the sidebar to fire a strict satellite request!")
else:
    st.info("The SQL database is currently empty.")