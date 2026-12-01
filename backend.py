import requests
import streamlit as st

LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -1.4800, "lon": 36.9600, "coords_str": "-1.4800°S, 36.9600°E",
        "microclimate": "Urban Pollution Trap", "particle_threshold_grey": 50, "particle_threshold_red": 100,
        "fallback_temp": 23.6, "fallback_hum": 52
    },
    "Lake Magadi (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -1.9000, "lon": 36.2833, "coords_str": "-1.9000°S, 36.2833°E",
        "microclimate": "Arid Alkaline Rift Basin", "particle_threshold_grey": 75, "particle_threshold_red": 150,
        "fallback_temp": 34.2, "fallback_hum": 29
    },
    "Shompole (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -2.0833, "lon": 36.1167, "coords_str": "-2.0833°S, 36.1167°E",
        "microclimate": "Arid Lowland Plains", "particle_threshold_grey": 70, "particle_threshold_red": 140,
        "fallback_temp": 32.0, "fallback_hum": 36
    },
    "Mashuru (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -2.1167, "lon": 37.1500, "coords_str": "-2.1167°S, 37.1500°E",
        "microclimate": "Semi-Arid Bushland", "particle_threshold_grey": 55, "particle_threshold_red": 110,
        "fallback_temp": 25.1, "fallback_hum": 48
    },
    "Namanga (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -2.5500, "lon": 36.7833, "coords_str": "-2.5500°S, 36.7833°E",
        "microclimate": "Border Transit Zone / Mountain Rain Shadow", "particle_threshold_grey": 50, "particle_threshold_red": 100,
        "fallback_temp": 22.4, "fallback_hum": 55
    },
    "Isinya (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -1.6700, "lon": 36.8500, "coords_str": "-1.6700°S, 36.8500°E",
        "microclimate": "Developing Industrial Corridor", "particle_threshold_grey": 55, "particle_threshold_red": 110,
        "fallback_temp": 24.0, "fallback_hum": 50
    },
    "Ngong Hills (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4167, "lon": 36.6333, "coords_str": "-1.4167°S, 36.6333°E",
        "microclimate": "High Altitude Highlands / Cold Ridge", "particle_threshold_grey": 35, "particle_threshold_red": 75,
        "fallback_temp": 17.5, "fallback_hum": 78
    },
    "Loitokitok (Kajiado South)": {
        "sub_county": "Kajiado South", "lat": -2.7500, "lon": 37.5167, "coords_str": "-2.7500°S, 37.5167°E",
        "microclimate": "Montane Slope Forest / Kilimanjaro Foothills", "particle_threshold_grey": 40, "particle_threshold_red": 80,
        "fallback_temp": 19.8, "fallback_hum": 64
    },
    "Kiserian (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4500, "lon": 36.6833, "coords_str": "-1.4500°S, 36.6833°E",
        "microclimate": "Semi-Humid Piedmont / Foot-Hills", "particle_threshold_grey": 45, "particle_threshold_red": 90,
        "fallback_temp": 21.2, "fallback_hum": 68
    }
}

@st.cache_data(ttl=60)
def fetch_live_telemetry(config):
    try:
        # Correct URL query parameter format
        url = f"https://open-meteo.com{config['lat']}&longitude={config['lon']}&current=temperature_2m,relative_humidity_2m"
        response = requests.get(url, timeout=7)
        response.raise_for_status()
        
        payload = response.json()["current"]
        temp_c = float(payload["temperature_2m"])
        humidity = float(payload["relative_humidity_2m"])
        
    except Exception as e:
        # PRINT THE EXACT NETWORK INTERNET ERROR TO STREAMLIT CLOUD LOGS
        print(f"❌ WEATHER API CONNECTION FAILED: {str(e)}")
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
            "status": "High Risk Notice", "hex": "#D32F2F",
            "precautions": ["Critical environmental triggers detected.", "Keep emergency rescue medication near.", "Minimize outdoor exposure."]
        }
    elif pm >= config["particle_threshold_grey"] or hum > 70.0 or temp < 17.0:
        return {
            "status": "Moderate Asthma Risk Notice", "hex": "#4A4A4A",
            "precautions": ["Atmospheric shifting observed.", "Verify your emergency rescue plan.", "Stay well hydrated."]
        }
    else:
        return {
            "status": "Perfect Environmental Conditions", "hex": "#2E7D32",
            "precautions": ["Metrics are within clean safety bounds.", "Air columns are clear.", "Maintain baseline schedules."]
        }
