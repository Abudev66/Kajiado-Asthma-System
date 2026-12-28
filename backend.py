import requests

LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "county": "Kajiado", "sub_county": "Kajiado East",
        "lat": -1.4800, "lon": 36.9600, "coords_str": "-1.4800°S, 36.9600°E",
        "microclimate": "Urban Pollution Trap", "fallback_temp": 23.6, "fallback_hum": 52,
        "temp_green": (21, 25), "temp_red_low": 15, "temp_red_high": 30,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Lake Magadi (Kajiado West)": {
        "county": "Kajiado", "sub_county": "Kajiado West",
        "lat": -1.9012, "lon": 36.2870, "coords_str": "-1.9012°S, 36.2870°E",
        "microclimate": "Arid Alkaline Rift Basin", "fallback_temp": 34.2, "fallback_hum": 29,
        "temp_green": (30, 34), "temp_red_low": 24, "temp_red_high": 39,
        "hum_green": (25, 40), "hum_red_low": 12, "hum_red_high": 55
    },
    "Shompole (Kajiado West)": {
        "county": "Kajiado", "sub_county": "Kajiado West",
        "lat": -2.0031, "lon": 36.0376, "coords_str": "-2.0031°S, 36.0376°E",
        "microclimate": "Arid Lowland Plains", "fallback_temp": 32.0, "fallback_hum": 36,
        "temp_green": (28, 32), "temp_red_low": 22, "temp_red_high": 38,
        "hum_green": (30, 45), "hum_red_low": 15, "hum_red_high": 60
    },
    "Mashuru (Kajiado East)": {
        "county": "Kajiado", "sub_county": "Kajiado East",
        "lat": -2.1167, "lon": 37.1500, "coords_str": "-2.1167°S, 37.1500°E",
        "microclimate": "Semi-Arid Bushland", "fallback_temp": 25.1, "fallback_hum": 48,
        "temp_green": (22, 26), "temp_red_low": 16, "temp_red_high": 32,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Namanga (Kajiado Central)": {
        "county": "Kajiado", "sub_county": "Kajiado Central",
        "lat": -2.5500, "lon": 36.7833, "coords_str": "-2.5500°S, 36.7833°E",
        "microclimate": "Border Transit Zone / Mountain Rain Shadow", "fallback_temp": 22.4, "fallback_hum": 55,
        "temp_green": (20, 24), "temp_red_low": 14, "temp_red_high": 30,
        "hum_green": (45, 60), "hum_red_low": 25, "hum_red_high": 75
    },
    "Isinya (Kajiado Central)": {
        "county": "Kajiado", "sub_county": "Kajiado Central",
        "lat": -1.6700, "lon": 36.8500, "coords_str": "-1.6700°S, 36.8500°E",
        "microclimate": "Developing Industrial Corridor", "fallback_temp": 24.0, "fallback_hum": 50,
        "temp_green": (22, 25), "temp_red_low": 16, "temp_red_high": 31,
        "hum_green": (40, 55), "hum_red_low": 25, "hum_red_high": 70
    },
    "Ngong Hills (Kajiado North)": {
        "county": "Kajiado", "sub_county": "Kajiado North",
        "lat": -1.4167, "lon": 36.6333, "coords_str": "-1.4167°S, 36.6333°E",
        "microclimate": "High Altitude Highlands / Cold Ridge", "fallback_temp": 17.5, "fallback_hum": 78,
        "temp_green": (15, 19), "temp_red_low": 8, "temp_red_high": 25,
        "hum_green": (65, 80), "hum_red_low": 40, "hum_red_high": 92
    },
    "Loitokitok (Kajiado South)": {
        "county": "Kajiado", "sub_county": "Kajiado South",
        "lat": -2.7500, "lon": 37.5167, "coords_str": "-2.7500°S, 37.5167°E",
        "microclimate": "Montane Slope Forest / Kilimanjaro Foothills", "fallback_temp": 19.8, "fallback_hum": 64,
        "temp_green": (17, 21), "temp_red_low": 10, "temp_red_high": 27,
        "hum_green": (55, 70), "hum_red_low": 30, "hum_red_high": 85
    },
    "Kiserian (Kajiado North)": {
        "county": "Kajiado", "sub_county": "Kajiado North",
        "lat": -1.4250, "lon": 36.6860, "coords_str": "-1.4250°S, 36.6860°E",
        "microclimate": "Cool Highland Peri-Urban", "fallback_temp": 20.5, "fallback_hum": 62,
        "temp_green": (18, 22), "temp_red_low": 11, "temp_red_high": 28,
        "hum_green": (55, 70), "hum_red_low": 30, "hum_red_high": 85
    },
    "Olokurto (Narok North)": {
        "county": "Narok", "sub_county": "Narok North",
        "lat": -0.59164, "lon": 35.83710, "coords_str": "0.5916°S, 35.8371°E",
        "microclimate": "Upper Mau Escarpment / Cold & Very Damp", "fallback_temp": 13.5, "fallback_hum": 82,
        "temp_green": (12, 16), "temp_red_low": 6, "temp_red_high": 22,
        "hum_green": (70, 85), "hum_red_low": 45, "hum_red_high": 94
    },
    "Mau Narok (Narok North)": {
        "county": "Narok", "sub_county": "Narok North",
        "lat": -0.6000, "lon": 36.0000, "coords_str": "-0.6000°S, 36.0000°E",
        "microclimate": "Highland Forest Margin / Heavy Morning Dew", "fallback_temp": 14.8, "fallback_hum": 79,
        "temp_green": (13, 17), "temp_red_low": 7, "temp_red_high": 23,
        "hum_green": (65, 82), "hum_red_low": 40, "hum_red_high": 93
    },
    "Olpusimoru (Narok North)": {
        "county": "Narok", "sub_county": "Narok North",
        "lat": -0.7167, "lon": 35.6667, "coords_str": "-0.7167°S, 35.6667°E",
        "microclimate": "Mau Forest Edge / Cool & Misty", "fallback_temp": 15.4, "fallback_hum": 76,
        "temp_green": (14, 18), "temp_red_low": 8, "temp_red_high": 24,
        "hum_green": (65, 80), "hum_red_low": 40, "hum_red_high": 92
    },
    "Sogoo (Narok South)": {
        "county": "Narok", "sub_county": "Narok South",
        "lat": -0.9500, "lon": 35.6833, "coords_str": "-0.9500°S, 35.6833°E",
        "microclimate": "Southern Mau Slopes / Evening Chill Zone", "fallback_temp": 17.2, "fallback_hum": 72,
        "temp_green": (15, 19), "temp_red_low": 9, "temp_red_high": 25,
        "hum_green": (60, 76), "hum_red_low": 38, "hum_red_high": 90
    },
    "Kilgoris (Trans Mara West)": {
        "county": "Narok", "sub_county": "Trans Mara West",
        "lat": -1.0000, "lon": 34.8667, "coords_str": "-1.0000°S, 34.8667°E",
        "microclimate": "Humid Agricultural Highland / High Spore Load", "fallback_temp": 20.4, "fallback_hum": 74,
        "temp_green": (18, 22), "temp_red_low": 12, "temp_red_high": 28,
        "hum_green": (60, 78), "hum_red_low": 40, "hum_red_high": 90
    },
    "Emurua Dikirr (Trans Mara East)": {
        "county": "Narok", "sub_county": "Trans Mara East",
        "lat": -0.9333, "lon": 35.0833, "coords_str": "-0.9333°S, 35.0833°E",
        "microclimate": "Elevated Ridge / Afternoon Cloud & Moisture Trap", "fallback_temp": 19.6, "fallback_hum": 73,
        "temp_green": (17, 21), "temp_red_low": 11, "temp_red_high": 27,
        "hum_green": (60, 77), "hum_red_low": 38, "hum_red_high": 90
    },
    "Suswa (Narok East)": {
        "county": "Narok", "sub_county": "Narok East",
        "lat": -1.0495, "lon": 36.3335, "coords_str": "-1.0495°S, 36.3335°E",
        "microclimate": "Rift Valley Floor / Dry Daytime & Cold Nights", "fallback_temp": 26.5, "fallback_hum": 38,
        "temp_green": (23, 27), "temp_red_low": 14, "temp_red_high": 33,
        "hum_green": (35, 50), "hum_red_low": 20, "hum_red_high": 68
    },
    "Mosiro (Narok East)": {
        "county": "Narok", "sub_county": "Narok East",
        "lat": -0.9680, "lon": 36.1292, "coords_str": "-0.9680°S, 36.1292°E",
        "microclimate": "Arid Rift Basin / High Dust & Dry Air", "fallback_temp": 30.8, "fallback_hum": 32,
        "temp_green": (27, 31), "temp_red_low": 20, "temp_red_high": 37,
        "hum_green": (28, 43), "hum_red_low": 15, "hum_red_high": 60
    },
    "Narosura (Narok South)": {
        "county": "Narok", "sub_county": "Narok South",
        "lat": -1.5500, "lon": 35.8833, "coords_str": "-1.5500°S, 35.8833°E",
        "microclimate": "Loita Foothills / Dry Winds & Temperature Inversion", "fallback_temp": 24.5, "fallback_hum": 44,
        "temp_green": (21, 25), "temp_red_low": 14, "temp_red_high": 31,
        "hum_green": (38, 53), "hum_red_low": 22, "hum_red_high": 70
    },
    "Sekenani (Narok West)": {
        "county": "Narok", "sub_county": "Narok West",
        "lat": -1.5210, "lon": 35.3374, "coords_str": "-1.5210°S, 35.3374°E",
        "microclimate": "Mara Savannah Plains / Wide Diurnal Swing", "fallback_temp": 25.2, "fallback_hum": 46,
        "temp_green": (22, 26), "temp_red_low": 14, "temp_red_high": 32,
        "hum_green": (40, 55), "hum_red_low": 22, "hum_red_high": 72
    },
}

def calculate_asthma_risk(metrics, config):
    temp = metrics["temperature"]
    hum = metrics["humidity"]

    if temp <= config["temp_red_low"] or temp >= config["temp_red_high"]:
        temp_zone = 2
    elif config["temp_green"][0] <= temp <= config["temp_green"][1]:
        temp_zone = 0
    else:
        temp_zone = 1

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
        r.raise_for_status()
        current = r.json()["current"]
        temp = round(float(current["temperature_2m"]), 1)
        hum = round(float(current["relative_humidity_2m"]), 1)
        source = "Live"
    except Exception:
        temp = config["fallback_temp"]
        hum = config["fallback_hum"]
        source = "Fallback"

    # Simple particle proxy: dry + hot = more dust
    if hum < 35:
        particle_index = "High - Dusty"
    elif hum < 55:
        particle_index = "Moderate"
    else:
        particle_index = "Low - Damp"

    return {
        "temperature": temp,
        "humidity": hum,
        "source": source,
        "particle_index": particle_index
    }
