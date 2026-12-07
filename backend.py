import requests
from datetime import datetime

# 1. UPDATED LOCATION DATA MAP WITH RESIDENTIAL COORDINATES AND MICROCLIMATE TARGETS
LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -1.4761, "lon": 36.9614,
        "coords_str": "-1.4761°S, 36.9614°E", "microclimate": "Urban Pollution Trap",
        "profile": "Semi-Arid Urban/Dusty",
        "fallback_temp": 23.6, "fallback_hum": 52,
        "temp_green": (21, 25), "temp_red_low": 15, "temp_red_high": 30,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Lake Magadi (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -1.9015, "lon": 36.2885,
        "coords_str": "-1.9015°S, 36.2885°E", "microclimate": "Arid Alkaline Rift Basin",
        "profile": "Alkaline Basin/Mabati",
        "fallback_temp": 34.2, "fallback_hum": 29,
        "temp_green": (30, 34), "temp_red_low": 24, "temp_red_high": 39,
        "hum_green": (25, 40), "hum_red_low": 12, "hum_red_high": 55
    },
    "Shompole (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -2.0725, "lon": 36.2035,
        "coords_str": "-2.0725°S, 36.2035°E", "microclimate": "Arid Lowland Plains",
        "profile": "Arid Savanna/Manyatta",
        "fallback_temp": 32.0, "fallback_hum": 36,
        "temp_green": (28, 32), "temp_red_low": 22, "temp_red_high": 38,
        "hum_green": (30, 45), "hum_red_low": 15, "hum_red_high": 60
    },
    "Mashuru (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -2.1043, "lon": 37.1294,
        "coords_str": "-2.1043°S, 37.1294°E", "microclimate": "Semi-Arid Bushland",
        "profile": "Semi-Arid Rangeland/Biomass",
        "fallback_temp": 25.1, "fallback_hum": 48,
        "temp_green": (22, 26), "temp_red_low": 16, "temp_red_high": 32,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Namanga (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -2.5433, "lon": 36.7905,
        "coords_str": "-2.5433°S, 36.7905°E", "microclimate": "Border Transit Zone / Mountain Rain Shadow",
        "profile": "Semi-Arid Rangeland/Biomass",
        "fallback_temp": 22.4, "fallback_hum": 55,
        "temp_green": (20, 24), "temp_red_low": 14, "temp_red_high": 30,
        "hum_green": (45, 60), "hum_red_low": 25, "hum_red_high": 75
    },
    "Isinya (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -1.6889, "lon": 36.8480,
        "coords_str": "-1.6889°S, 36.8480°E", "microclimate": "Developing Industrial Corridor",
        "profile": "Semi-Arid Urban/Dusty",
        "fallback_temp": 24.0, "fallback_hum": 50,
        "temp_green": (22, 25), "temp_red_low": 16, "temp_red_high": 31,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Ngong Hills (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4095, "lon": 36.6384,
        "coords_str": "-1.4095°S, 36.6384°E", "microclimate": "High Altitude Highlands / Cold Ridge",
        "profile": "High-Altitude Urban/Cold",
        "fallback_temp": 17.5, "fallback_hum": 78,
        "temp_green": (15, 19), "temp_red_low": 8, "temp_red_high": 25,
        "hum_green": (65, 80), "hum_red_low": 40, "hum_red_high": 92
    },
    "Loitokitok (Kajiado South)": {
        "sub_county": "Kajiado South", "lat": -2.9250, "lon": 37.5100,
        "coords_str": "-2.9250°S, 37.5100°E", "microclimate": "Montane Slope Forest / Kilimanjaro Foothills",
        "profile": "High-Altitude Urban/Cold",
        "fallback_temp": 19.8, "fallback_hum": 64,
        "temp_green": (17, 21), "temp_red_low": 10, "temp_red_high": 27,
        "hum_green": (55, 70), "hum_red_low": 30, "hum_red_high": 85
    },
    "Kiserian (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4275, "lon": 36.6865,
        "coords_str": "-1.4275°S, 36.6865°E", "microclimate": "Cool Highland Peri-Urban",
        "profile": "High-Altitude Urban/Cold",
        "fallback_temp": 20.5, "fallback_hum": 62,
        "temp_green": (18, 22), "temp_red_low": 11, "temp_red_high": 28,
        "hum_green": (55, 70), "hum_red_low": 30, "hum_red_high": 85
    },
}

def calculate_asthma_risk(metrics, config):
    temp = metrics["temperature"]
    hum = metrics["humidity"]

    # Temp zone using THIS location's own range
    if temp <= config["temp_red_low"] or temp >= config["temp_red_high"]:
        temp_zone = 2
    elif config["temp_green"][0] <= temp <= config["temp_green"][1]:
        temp_zone = 0
    else:
        temp_zone = 1

    # Humidity zone using THIS location's own range
    if hum <= config["hum_red_low"] or hum >= config["hum_red_high"]:
        hum_zone = 2
    elif config["hum_green"][0] <= hum <= config["hum_green"][1]:
        hum_zone = 0
    else:
        hum_zone = 1

    worst = max(temp_zone, hum_zone)

    if worst == 0:
        return {
            "status": "GREEN - PERFECT",
            "hex": "#2E7D32",
            "precautions": ["Normal for this area", "Airway stays hydrated", "Safe for normal outdoor activity"]
        }
    if worst == 1:
        return {
            "status": "YELLOW - CAUTION",
            "hex": "#F9A825",
            "precautions": ["Slightly off normal for this area", "Sensitive people may cough", "Keep inhaler nearby"]
        }
    return {
        "status": "RED ALERT - BREACHED",
        "hex": "#D32F2F",
        "precautions": ["Extreme for this area", "High risk of bronchospasm", "Stay indoors if possible, use inhaler as prescribed"]
    }

# 2. UPDATED TELEMETRY FUNCTION CONVERTING OUTDOOR SENSOR DATA INTO TRUE INDOOR EXPOSURE
def fetch_live_telemetry(config):
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": config["lat"], 
            "longitude": config["lon"], 
            "current": "temperature_2m,relative_humidity_2m", 
            "timezone": "Africa/Nairobi"
        }
        r = requests.get(url, params=params, timeout=8)
        current = r.json()["current"]
        base_temp = float(current["temperature_2m"])
        base_rh = float(current["relative_humidity_2m"])
        source = "Live"
    except Exception:
        base_temp = config["fallback_temp"]
        base_rh = config["fallback_hum"]
        source = "Fallback"

    current_hour = datetime.now().hour
    profile = config.get("profile", "Standard Baseline")
    
    # Defaults
    indoor_temp = base_temp
    indoor_rh = base_rh
    pm_modifier = 1.0

    # A. Outdoor Microclimate Tweaks & Indoor Structure Corrections
    if profile == "Alkaline Basin/Mabati":
        # Night thermal battery retention over salt flats vs rapid daytime solar radiation
        if current_hour >= 18 or current_hour < 6:
            base_temp += 0.8
            base_rh -= 2.0
            indoor_temp = base_temp - 1.0  # Rapid roof radiant heat loss at night
            indoor_rh = min(95.0, base_rh + 12.0)  # Condensation risk
        else:
            indoor_temp = base_temp + 4.5  # Intense daytime mabati roof heat trap
            indoor_rh = max(10.0, base_rh - 15.0)
        pm_modifier = 1.4  # Highly irritating fine airborne chemical alkaline dust

    elif profile == "Arid Savanna/Manyatta":
        # Rapid nighttime open-ground cooling
        if current_hour >= 18 or current_hour < 6:
            base_temp -= 0.7
            base_rh += 2.0
            indoor_temp = base_temp + 1.5  # Thick mud walls insulate and hold lingering heat
            indoor_rh = min(95.0, base_rh + 5.0)
        else:
            indoor_temp = base_temp - 2.5  # Mud/Thatch blocks intense solar rays during day
            indoor_rh = base_rh + 5.0
            
        # Biomass evening smoke penalty window
        pm_modifier = 2.5 if (17 <= current_hour <= 21) else 1.2

    elif profile == "High-Altitude Urban/Cold":
        # Cold mountain ridge dampness vectors
        indoor_temp = base_temp - 1.5 if (current_hour < 6 or current_hour >= 18) else base_temp
        indoor_rh = min(100.0, base_rh + 15.0)  # Severe localized morning condensation
        pm_modifier = 1.0

    elif profile == "Semi-Arid Urban/Dusty":
        # Concrete walls trapping urban smog/industrial heat
        if 11 <= current_hour <= 16:
            indoor_temp = base_temp + 3.0
            indoor_rh = max(15.0, base_rh - 10.0)
        pm_modifier = 1.8  # Persistent urban manufacturing/quarry particulate matter load

    elif profile == "Semi-Arid Rangeland/Biomass":
        # Transitional pastoral rural housing variations
        indoor_temp = base_temp + 1.0 if (current_hour < 6 or current_hour >= 18) else base_temp - 1.5
        indoor_rh = base_rh + 5.0
        pm_modifier = 2.0 if (17 <= current_hour <= 21) else 1.3

    # Calculate final Particle Index using realistic indoor values and the context multiplier
    final_temp = round(indoor_temp, 1)
    final_rh = round(indoor_rh, 1)
    
    calculated_particle = 45 + max(0, 35 - final_rh) * 1.2 + max(0, final_temp - 25) * 1.5
    final_particle = round(calculated_particle * pm_modifier, 1)

    return {
        "temperature": final_temp, 
        "humidity": final_rh, 
        "particle_index": final_particle, 
        "source": f"{source} (Microclimate Adjusted)"
    }
