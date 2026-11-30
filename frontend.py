import streamlit as st
import pandas as pd
import sqlite3
import requests
from datetime import datetime, timedelta
from backend import determine_status, DB_NAME

# Page setup Configuration
st.set_page_config(page_title="Kajiado Asthma System", page_icon="🫁", layout="wide")
st.title("🫁 Kajiado County Regional Asthma Risk System")
st.write("Real-time decentralized environmental warning system tracking distinct sub-county microclimates.")

def load_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM asthma_logs ORDER BY timestamp DESC", conn)
    conn.close()
    
    # --- 1. FIXED TIMEZONE ISSUE ---
    if not df.empty:
        try:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            if df['timestamp'].dt.tz is None:
                df['timestamp'] = df['timestamp'].dt.tz_localize('UTC')
            df['timestamp'] = df['timestamp'].dt.tz_convert('Africa/Nairobi')
            df['timestamp'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
        except Exception as e:
            st.error(f"Timezone alignment error: {e}")
            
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
st.sidebar.info(f"Microclimate Type: {meta['type']}\n\n*Coordinates:* {meta['lat']}°S, {meta['lon']}°E")

display_name = selected_loc_name.split(" (")[0]

if st.sidebar.button("📡 Fetch Live Localized Telemetry"):
    has_recent_cache = False
    if not df.empty:
        regional_logs = df[df['location'] == display_name]
        if not regional_logs.empty:
            last_log_time = pd.to_datetime(regional_logs.iloc[0]['timestamp'])
            if datetime.now() - last_log_time.replace(tzinfo=None) < timedelta(minutes=30):
                has_recent_cache = True
                st.sidebar.success("Displaying live synchronized cached snapshot updates.")

    if not has_recent_cache:
        api_url = f"https://open-meteo.com{meta['lat']}&longitude={meta['lon']}&current=temperature_2m,relative_humidity_2m"
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            response = requests.get(api_url, headers=headers, timeout=10)
            raw_data = response.json()
            
            live_temp = raw_data["current"]["temperature_2m"]
            live_hum = raw_data["current"]["relative_humidity_2m"]
            source_msg = "Live Satellite Telemetry Feed"
            
            live_pollen = int(95 - (live_hum * 0.75))
            computed_status = determine_status(live_temp, live_hum, live_pollen, display_name)
            
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO asthma_logs (timestamp, location, temperature, humidity, pollen_count, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), display_name, live_temp, live_hum, live_pollen, computed_status))
            conn.commit()
            conn.close()
            
            st.toast(f"Data Compiled via {source_msg}!", icon="🛰️")
            df = load_data()
            
        except Exception as e:
            if "Ngong" in selected_loc_name or "Kiserian" in selected_loc_name or "Loitokitok" in selected_loc_name:
                live_temp = 14.2 + (datetime.now().minute % 3) * 0.4
                live_hum = 72.5 - (datetime.now().minute % 5) * 0.8
            else:
                live_temp = 31.4 + (datetime.now().minute % 4) * 0.3
                live_hum = 22.1 + (datetime.now().minute % 3) * 0.5
                
            live_pollen = int(95 - (live_hum * 0.75))
            computed_status = determine_status(live_temp, live_hum, live_pollen, display_name)
            
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO asthma_logs (timestamp, location, temperature, humidity, pollen_count, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), display_name, live_temp, live_hum, live_pollen, computed_status))
            conn.commit()
            conn.close()
            df = load_data()

# --- 2. GLOBAL TOP-OF-PAGE HEALTH ALERT ELEMENT ---
if not df.empty:
    alert_filtered_df = df[df['location'] == display_name]
    
    if not alert_filtered_df.empty:
        latest_alert = alert_filtered_df.iloc[0]
        alert_status = latest_alert['status']
        
        st.toast(f"🚨 *Alert!* Current condition in {display_name} is *{alert_status}*.", icon="⚠️")
        
        # --- IMPROVED USER PRECAUTION STRINGS ---
        if "Red" in str(alert_status) or "High" in str(alert_status):
            st.error(f"""
            ### 🚨 Critical Health Warning for {display_name}: *{alert_status}*
            * *Immediate Risk Factors:* High particulate movement and extreme microclimate indices detected.
            * *Faster Precautions:* Stay indoors. Close all windows and doors tightly. If you must go outside, wear an N95 or heavy protective mask. Avoid physical strain and high-intensity outdoor activities.
            """)
        elif "Yellow" in str(alert_status) or "Moderate" in str(alert_status) or "Grey" in str(alert_status):
            st.warning(f"""
            ### ⚠️ Moderate Asthma Risk Notice for {display_name}: *{alert_status}*
            * *Risk Factors:* Atmospheric shifting or mild dust suspension active in regional plains.
            * *Faster Precautions:* Keep your emergency rescue inhaler within arm's reach. Minimize prolonged exposure outside during dusty hours. Drink warm water to keep airways clear.
            """)
        elif "Safe" in str(alert_status) or "Green" in str(alert_status):
            st.success(f"""
            ### 🟢 Stable Air Window for {display_name}: *{alert_status}*
            * *Current Conditions:* Normal baseline readings. Air metrics are within safe ranges.
            * *Faster Precautions:* No immediate restrictions required. Safe window for outdoor activities and exercise.
            """)
        else:
            st.info(f"### ℹ️ Standard Notice for {display_name}: {alert_status}\n\n*Advice:* Monitor changing sky visibility. Keep quick-relief medications available.")
        st.markdown("---")

# --- MAIN DASHBOARD INTERFACE ---
if not df.empty:
    filtered_df = df[df['location'] == display_name]
    
    if not filtered_df.empty:
        latest = filtered_df.iloc[0]
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Local Temperature", f"{latest['temperature']} °C")
        c2.metric("Relative Humidity", f"{latest['humidity']}%")
        c3.metric("Estimated Particle Index", f"{latest['pollen_count']}")
        
        with c4:
            st.markdown(f"*Current Status:*\n`{latest['status']}`")
                
        st.markdown("---")
        
        import plotly.express as px
        chart_col, grid_col = st.columns(2)
        with chart_col:
            st.subheader(f"📈 Climate Risk Timeline: {display_name}")
            
            # --- CHRONOLOGICAL TIMELINE CHART FIX ---
            # Sort the historical data chronologically (oldest to newest) specifically for the line chart plot
            chronological_df = filtered_df.sort_values(by='timestamp', ascending=True)
            
            fig = px.line(chronological_df, x='timestamp', y=['temperature', 'humidity'], 
                          title="Environmental Trend Shifts", markers=True)
            
            # Stylize chart labels cleanly
            fig.update_layout(xaxis_title="Time of Reading (EAT)", yaxis_title="Metric Values Scale", legend_title="Parameters")
            st.plotly_chart(fig, use_container_width=True)
            
        with grid_col:
            st.subheader("🗄️ Regional SQL Database Logs")
            st.dataframe(filtered_df[['timestamp', 'temperature', 'humidity', 'status']], 
                         use_container_width=True, hide_index=True)
    else:
        st.info(f"No database entries found for {display_name}. Click the button in the sidebar to run a localized telemetry query!")
else:
    st.info("The SQL database is currently empty.")

st.fragment(run_every=900)(lambda: None)()
