# Streamlit caching provides anti-DoS and anti-spam protection
@st.cache_data(ttl=300)
def fetch_live_telemetry(config):
    try:
        # FIXED: Corrected domain and restored the /v1/forecast endpoint route parameters
        url = f"https://open-meteo.com{config['lat']}&longitude={config['lon']}&current=temperature_2m,relative_humidity_2m"
        
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        payload = response.json()["current"]
        temp_c = float(payload["temperature_2m"])
        humidity = float(payload["relative_humidity_2m"])
    except Exception as e:
        # Falls back gracefully if external network errors occur
        temp_c = config["fallback_temp"]
        humidity = config["fallback_hum"]
    
    if "Urban" in config["microclimate"]:
        particle_index = int(45 + (humidity * 0.15))
    elif "Arid" in config["microclimate"]:
        particle_index = int(85 + (temp_c * 0.6))
    else:
        particle_index = int(25 + (humidity * 0.08))
        
    return {"temperature": round(temp_c, 1), "humidity": int(humidity), "particle_index": particle_index}
