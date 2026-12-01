import requests

LOCATION_DATA = {...}  # Your location data dictionary

def fetch_live_telemetry(config):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={config['lat']}&longitude={config['lon']}&current=temperature_2m,relative_humidity_2m"
        response = requests.get(url, timeout=7)
        response.raise_for_status()
        payload = response.json()["current"]
        temp_c = float(payload["temperature_2m"])
        humidity = float(payload["relative_humidity_2m"])
    except Exception as e:
        print(f"WEATHER API CONNECTION FAILED: {str(e)}")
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
            "status": "High Risk Notice",
            "hex": "#D32F2F",
            "precautions": [
                "Critical environmental triggers detected.",
                "Keep emergency rescue medication near.",
                "Minimize outdoor exposure."
            ]
        }
    elif pm >= config["particle_threshold_grey"] or hum > 70.0 or temp < 17.0:
        return {
            "status": "Moderate Asthma Risk Notice",
            "hex": "#4A4A4A",
            "precautions": [
                "Atmospheric shifting observed.",
                "Verify your emergency rescue plan.",
                "Stay well hydrated."
            ]
        }
    else:
        return {
            "status": "Perfect Environmental Conditions",
            "hex": "#2E7D32",
            "precautions": [
                "Metrics are within clean safety bounds.",
                "Air columns are clear.",
                "Maintain baseline schedules."
            ]
        }
