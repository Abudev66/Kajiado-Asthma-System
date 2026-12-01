import requests

LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -1.4800, "lon": 36.9600,
        "coords_str": "-1.4800°S, 36.9600°E", "microclimate": "Urban Pollution Trap",
        "fallback_temp": 23.6, "fallback_hum": 52
    },
    "Lake Magadi (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -1.9000, "lon": 36.2833,
        "coords_str": "-1.9000°S, 36.2833°E", "microclimate": "Arid Alkaline Rift Basin",
        "fallback_temp": 34.2, "fallback_hum": 29
    },
    "Shompole (Kajiado West)": {
        "sub_county": "Kajiado West", "lat": -2.0833, "lon": 36.1167,
        "coords_str": "-2.0833°S, 36.1167°E", "microclimate": "Arid Lowland Plains",
        "fallback_temp": 32.0, "fallback_hum": 36
    },
    "Mashuru (Kajiado East)": {
        "sub_county": "Kajiado East", "lat": -2.1167, "lon": 37.1500,
        "coords_str": "-2.1167°S, 37.1500°E", "microclimate": "Semi-Arid Bushland",
        "fallback_temp": 25.1, "fallback_hum": 48
    },
    "Namanga (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -2.5500, "lon": 36.7833,
        "coords_str": "-2.5500°S, 36.7833°E", "microclimate": "Border Transit Zone / Mountain Rain Shadow",
        "fallback_temp": 22.4, "fallback_hum": 55
    },
    "Isinya (Kajiado Central)": {
        "sub_county": "Kajiado Central", "lat": -1.6700, "lon": 36.8500,
        "coords_str": "-1.6700°S, 36.8500°E", "microclimate": "Developing Industrial Corridor",
        "fallback_temp": 24.0, "fallback_hum": 50
    },
    "Ngong Hills (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4167, "lon": 36.6333,
        "coords_str": "-1.4167°S, 36.6333°E", "microclimate": "High Altitude Highlands / Cold Ridge",
        "fallback_temp": 17.5, "fallback_hum": 78
    },
    "Loitokitok (Kajiado South)": {
        "sub_county": "Kajiado South", "lat": -2.7500, "lon": 37.5167,
        "coords_str": "-2.7500°S, 37.5167°E", "microclimate": "Montane Slope Forest / Kilimanjaro Foothills",
        "fallback_temp": 19.8, "fallback_hum": 64
    },
    "Kiserian (Kajiado North)": {
        "sub_county": "Kajiado North", "lat": -1.4250, "lon": 36.6860,
        "coords_str": "-1.4250°S, 36.6860°E", "microclimate": "Cool Highland Peri-Urban",
        "fallback_temp": 20.5, "fallback_hum": 62
    },
}

def _temp_zone(temp_c):
    if temp_c <= 10.0 or temp_c >= 29.4:
        return 2  # Red
    if 20.0 <= temp_c <= 22.0:
        return 0  # Green
    return 1  # Yellow

def _humidity_zone(hum):
    if hum >= 60 or hum < 30:
        return 2  # Red
    if 35 <= hum <= 50:
        return 0  # Green
    return 1  # Yellow

def calculate_asthma_risk(metrics, config):
    temp = metrics["temperature"]
    hum = metrics["humidity"]
    worst = max(_temp_zone(temp), _humidity_zone(hum))

    if worst == 0:
        return {
            "status": "GREEN - PERFECT",
            "hex": "#2E7D32",
            "precautions": [
                "Optimal: Airway tissue stays naturally hydrated",
                "Minimal dust mite or mold activity",
                "Safe for normal outdoor activity"
            ]
        }
    if worst == 1:
        return {
            "status": "YELLOW - CAUTION",
            "hex": "#F9A825",
            "precautions": [
                "Sub-optimal: Air is slightly dry or slightly damp",
                "Sensitive individuals may have mild coughing or irritation",
                "Keep inhaler nearby, limit long outdoor exercise"
            ]
        }
    return {
        "status": "RED ALERT - BREACHED",
        "hex": "#D32F2F",
        "precautions": [
            "High-Risk: Extreme thresholds can trigger bronchospasm",
            "Stay indoors if possible",
            "Use inhaler as prescribed, wear a mask outdoors"
        ]
    }

def fetch_live_telemetry(config):
    # Real weather from Open-Meteo, no API key needed
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": config["lat"],
            "longitude": config["lon"],
            "current": "temperature_2m,relative_humidity_2m",
            "timezone": "Africa/Nairobi"
        }
        r = requests.get(url, params=params, timeout=8)
        data = r.json()
        current = data["current"]
        temp = round(float(current["temperature_2m"]), 1)
        hum = round(float(current["relative_humidity_2m"]), 1)
        source = "Live"
    except Exception:
        temp = config["fallback_temp"]
        hum = config["fallback_hum"]
        source = "Fallback"

    # Simple particle estimate from dryness and heat, stable for same weather
    particle = round(45 + max(0, 35 - hum) * 1.2 + max(0, temp - 25) * 1.5, 1)

    return {
        "temperature": temp,
        "humidity": hum,
        "particle_index": particle,
        "source": source
    }
