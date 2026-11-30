import datetime

# Comprehensive regional mapping configuration data
LOCATION_DATA = {
    "Kitengela (Kajiado East)": {
        "sub_county": "Kajiado East",
        "lat": -1.4800,
        "lon": 36.9600,
        "coords_str": "-1.4800°S, 36.9600°E",
        "microclimate": "Urban Pollution Trap",
        "particle_threshold_grey": 50,
        "particle_threshold_red": 100
    },
    "Lake Magadi (Kajiado West)": {
        "sub_county": "Kajiado West",
        "lat": -1.9000,
        "lon": 36.2833,
        "coords_str": "-1.9000°S, 36.2833°E",
        "microclimate": "Arid Alkaline Rift Basin",
        "particle_threshold_grey": 75,
        "particle_threshold_red": 150
    },
    "Shompole (Kajiado West)": {
        "sub_county": "Kajiado West",
        "lat": -2.0833,
        "lon": 36.1167,
        "coords_str": "-2.0833°S, 36.1167°E",
        "microclimate": "Arid Lowland Plains",
        "particle_threshold_grey": 70,
        "particle_threshold_red": 140
    },
    "Mashuru (Kajiado East)": {
        "sub_county": "Kajiado East",
        "lat": -2.1167,
        "lon": 37.1500,
        "coords_str": "-2.1167°S, 37.1500°E",
        "microclimate": "Semi-Arid Bushland",
        "particle_threshold_grey": 55,
        "particle_threshold_red": 110
    },
    "Namanga (Kajiado Central)": {
        "sub_county": "Kajiado Central",
        "lat": -2.5500,
        "lon": 36.7833,
        "coords_str": "-2.5500°S, 36.7833°E",
        "microclimate": "Border Transit Zone / Mountain Rain Shadow",
        "particle_threshold_grey": 50,
        "particle_threshold_red": 100
    },
    "Isinya (Kajiado Central)": {
        "sub_county": "Kajiado Central",
        "lat": -1.6700,
        "lon": 36.8500,
        "coords_str": "-1.6700°S, 36.8500°E",
        "microclimate": "Developing Industrial Corridor",
        "particle_threshold_grey": 55,
        "particle_threshold_red": 110
    },
    "Ngong Hills (Kajiado North)": {
        "sub_county": "Kajiado North",
        "lat": -1.4167,
        "lon": 36.6333,
        "coords_str": "-1.4167°S, 36.6333°E",
        "microclimate": "High Altitude Highlands / Cold Ridge",
        "particle_threshold_grey": 35,
        "particle_threshold_red": 75
    },
    "Loitokitok (Kajiado South)": {
        "sub_county": "Kajiado South",
        "lat": -2.7500,
        "lon": 37.5167,
        "coords_str": "-2.7500°S, 37.5167°E",
        "microclimate": "Montane Slope Forest / Kilimanjaro Foothills",
        "particle_threshold_grey": 40,
        "particle_threshold_red": 80
    },
    "Kiserian (Kajiado North)": {
        "sub_county": "Kajiado North",
        "lat": -1.4500,
        "lon": 36.6833,
        "coords_str": "-1.4500°S, 36.6833°E",
        "microclimate": "Semi-Humid Piedmont / Foot-Hills",
        "particle_threshold_grey": 45,
        "particle_threshold_red": 90
    }
}

def fetch_live_telemetry(location_name):
    """
    Simulates real-time hardware telemetry input parsing.
    """
    if "Kitengela" in location_name:
        return {"temperature": 23.6, "humidity": 52.0, "particle_index": 56}
    elif "Ngong" in location_name:
        return {"temperature": 18.2, "humidity": 76.0, "particle_index": 28}
    elif "Magadi" in location_name:
        return {"temperature": 34.1, "humidity": 29.0, "particle_index": 112}
    elif "Loitokitok" in location_name:
        return {"temperature": 20.4, "humidity": 61.0, "particle_index": 34}
    else:
        return {"temperature": 24.0, "humidity": 50.0, "particle_index": 45}

def calculate_asthma_risk(telemetry, config):
    """
    Evaluates raw metrics against location triggers to return safety colors.
    """
    pm = telemetry["particle_index"]
    temp = telemetry["temperature"]
    hum = telemetry["humidity"]
    
    # Check for High Risk (Red)
    if pm >= config["particle_threshold_red"] or hum > 85.0 or temp < 14.0:
        return {
            "status": "High Risk Notice",
            "hex": "#D32F2F",
            "precautions": [
                "Severe environmental trigger risk detected.",
                "Keep your active rescue inhaler within arm's reach.",
                "Minimize physical outdoor exposure. Keep room windows closed."
            ]
        }
    
    # Check for Moderate Risk (Grey)
    elif pm >= config["particle_threshold_grey"] or hum > 70.0 or temp < 17.0:
        return {
            "status": "Moderate Asthma Risk Notice",
            "hex": "#4A4A4A",
            "precautions": [
                "Atmospheric shifting or heightened localized suspended particles.",
                "Verify your emergency rescue layout plan.",
                "Drink warm water regularly to keep respiratory airways clear."
            ]
        }
    
    # Perfect / Baseline Safety (Green)
    else:
        return {
            "status": "Perfect Environmental Conditions",
            "hex": "#2E7D32",
            "precautions": [
                "Environmental metrics match clean respiratory safety bounds.",
                "Air quality and climate conditions are clear.",
                "Continue standard controller medication as prescribed."
            ]
        }
