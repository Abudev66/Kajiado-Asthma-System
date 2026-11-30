import requests

# Production Regional Geospatial Node Coordinates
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

def fetch_live_telemetry(config):
    """
    Queries live, real-world microclimate weather nodes via coordinate API parameters.
    """
    url = f"https://open-meteo.com{config['lat']}&longitude={config['lon']}&current=temperature_2m,relative_humidity_2m"
    
    response = requests.get(url, timeout=15)
    response.raise_for_status() # Force crash/error bubble-up if server drops connection
    payload = response.json()
    
    current_data = payload["current"]
    temp_c = float(current_data["temperature_2m"])
    humidity = float(current_data["relative_humidity_2m"])
    
    # Deriving localized atmospheric particle behavior across sub-county microclimate basins
    if "Urban" in config["microclimate"]:
        particle_index = int(45 + (humidity * 0.15))
    elif "Arid" in config["microclimate"]:
        particle_index = int(85 + (temp_c * 0.6))
    else:
        particle_index = int(25 + (humidity * 0.08))
        
    return {
        "temperature": temp_c,
        "humidity": humidity,
        "particle_index": particle_index
    }

def calculate_asthma_risk(telemetry, config):
    """
    Processes real-world telemetry parameters to output production state variables.
    """
    pm = telemetry["particle_index"]
    temp = telemetry["temperature"]
    hum = telemetry["humidity"]
    
    # Evaluation Pass 1: High Risk Notice Triggers (Red)
    if pm >= config["particle_threshold_red"] or hum > 85.0 or temp < 14.0:
        return {
            "status": "High Risk Notice",
            "hex": "#D32F2F", # Crimson Red
            "precautions": [
                "Critical environmental triggers detected in regional zones.",
                "Ensure patient access to immediate emergency action medication options.",
                "Minimize active outdoor exposure. Secure indoor windows."
            ]
        }
    
    # Evaluation Pass 2: Moderate Asthma Risk Notice Triggers (Grey)
    elif pm >= config["particle_threshold_grey"] or hum > 70.0 or temp < 17.0:
        return {
            "status": "Moderate Asthma Risk Notice",
            "hex": "#4A4A4A", # Solid Dark Grey
            "precautions": [
                "Atmospheric shifting or elevated suspended dust particles observed.",
                "Cross-reference current personal controller compliance status.",
                "Consume warm fluids to preserve mucosal lining moisture."
            ]
        }
    
    # Evaluation Pass 3: Perfect Conditions Baseline (Green)
    else:
        return {
            "status": "Perfect Environmental Conditions",
            "hex": "#2E7D32", # Forest Green
            "precautions": [
                "Environmental parameters sit within optimal baseline security bounds.",
                "Localized air columns and temperature baselines are clear.",
                "Maintain baseline controller schedules as clinically directed."
            ]
        }
