import requests

LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "sub_county": "Kajiado East",
        "lat": -1.4761,
        "lon": 36.9614,
        "coords_str": "-1.4761°S, 36.9614°E",
        "microclimate": "Urban Pollution Trap",
        "fallback_temp": 23.6,
        "fallback_hum": 52,
        "temp_green": (21, 25),
        "temp_red_low": 15,
        "temp_red_high": 30,
        "hum_green": (40, 55),
        "hum_red_low": 25,
        "hum_red_high": 70
    },
    "Lake Magadi (Kajiado West)": {
        "sub_county": "Kajiado West",
        "lat": -1.9015,
        "lon": 36.2885,
        "coords_str": "-1.9015°S, 36.2885°E",
        "microclimate": "Arid Alkaline Rift Basin",
        "fallback_temp": 34.2,
        "fallback_hum": 29,
        "temp_green": (30, 34),
        "temp_red_low": 24,
        "temp_red_high": 39,
        "hum_green": (25, 40),
        "hum_red_low": 12,
        "hum_red_high": 55
    },
    "Shompole (Kajiado West)": {
        "sub_county": "Kajiado West",
        "lat": -2.0725,
        "lon": 36.2035,
        "coords_str": "-2.0725°S, 36.2035°E",
        "microclimate": "Arid Lowland Plains",
        "fallback_temp": 32.0,
        "fallback_hum": 36,
        "temp_green": (28, 32),
        "temp_red_low": 22,
        "temp_red_high": 38,
        "hum_green": (30, 45),
        "hum_red_low": 15,
        "hum_red_high": 60
    },
    "Mashuru (Kajiado East)": {
        "sub_county": "Kajiado East",
        "lat": -2.1043,
        "lon": 37.1294,
        "coords_str": "-2.1043°S, 37.1294°E",
        "microclimate": "Semi-Arid Bushland",
        "fallback_temp": 25.1,
        "fallback_hum": 48,
        "temp_green": (22, 26),
        "temp_red_low": 16,
        "temp_red_high": 32,
        "hum_green": (40, 55),
        "hum_red_low": 25,
        "hum_red_high": 70
    },
    "Namanga (Kajiado Central)": {
        "sub_county": "Kajiado Central",
        "lat": -2.5433,
        "lon": 36.7905,
        "coords_str": "-2.5433°S, 36.7905°E",
        "microclimate": "Border Transit Zone / Mountain Rain Shadow",
        "fallback_temp": 22.4,
        "fallback_hum": 55,
        "temp_green": (20, 24),
        "temp_red_low": 14,
        "temp_red_high": 30,
        "hum_green": (45, 60),
        "hum_red_low": 25,
        "hum_red_high": 75
    },
    "Isinya (Kajiado Central)": {
        "sub_county": "Kajiado Central",
        "lat": -1.6889,
        "lon": 36.8480,
        "coords_str": "-1.6889°S, 36.8480°E",
        "microclimate": "Developing Industrial Corridor",
        "fallback_temp": 24.0,
        "fallback_hum": 50,
        "temp_green": (22, 25),
        "temp_red_low": 16,
        "temp_red_high": 31,
        "hum_green": (40, 55),
        "hum_red_low": 25,
        "hum_red_high": 70
    },
    "Ngong Hills (Kajiado North)": {
        "sub_county": "Kajiado North",
        "lat": -1.4095,
        "lon": 36.6384,
        "coords_str": "-1.4095°S, 36.6384°E",
        "microclimate": "High Altitude Highlands / Cold Ridge",
        "fallback_temp": 17.5,
        "fallback_hum": 78,
        "temp_green": (15, 19),
        "temp_red_low": 8,
        "temp_red_high": 25,
        "hum_green": (65, 80),
        "hum_red_low": 40,
        "hum_red_high": 92
    },
    "Loitokitok (Kajiado South)": {
        "sub_county": "Kajiado South",
        "lat": -2.9250,
        "lon": 37.5100,
        "coords_str": "-2.9250°S, 37.5100°E",
        "microclimate": "Montane Slope Forest / Kilimanjaro Foothills",
        "fallback_temp": 19.8,
        "fallback_hum": 64,
        "temp_green": (17, 21),
        "temp_red_low": 10,
        "temp_red_high": 27,
        "hum_green": (55, 70),
        "hum_red_low": 30,
        "hum_red_high": 85
    },
    "Kiserian (Kajiado North)": {
        "sub_county": "Kajiado North",
        "lat": -1.4275,
        "lon": 36.6865,
        "coords_str": "-1.4275°S, 36.6865°E",
        "microclimate": "Cool Highland Peri-Urban",
        "fallback_temp": 20.5,
        "fallback_hum": 62,
        "temp_green": (18, 22),
        "temp_red_low": 11,
        "temp_red_high": 28,
        "hum_green": (55, 70),
        "hum_red_low": 30,
        "hum_red_high": 85
    }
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
        params = {"latitude": config["lat"], "longitude": config["lon"], "current": "temperature_2m,relative_humidity_2m", "timezone": "Africa/Nairobi"}
        r = requests.get(url, params=params, timeout=8)
        current = r.json()["current"]
        temp = round(float(current["temperature_2m"]), 1)
        hum = round(float(current["relative_humidity_2m"]), 1)
        source = "Live"
    except Exception:
        temp = config["fallback_temp"]
        hum = config["fallback_hum"]
        source = "Fallback"
    particle = round(45 + max(0, 35 - hum) * 1.2 + max(0, temp - 25) * 1.5, 1)
    return {"temperature": temp, "humidity": hum, "particle_index": particle, "source": source}


Frontend (e.g., app.py):

import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from
