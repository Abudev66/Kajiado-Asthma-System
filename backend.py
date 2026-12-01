LOCATION_DATA = {
    "Lake Magadi": {
        "sub_county": "Kajiado West",
        "microclimate": "Hot saline lake basin, dusty and dry",
        "coords_str": "-1.8667, 36.2833",
        "lat": -1.8667,
        "lon": 36.2833,
    },
    "Kiserian": {
        "sub_county": "Kajiado North",
        "microclimate": "Cool highland, peri-urban dust",
        "coords_str": "-1.4250, 36.6860",
        "lat": -1.4250,
        "lon": 36.6860,
    },
    "Ngong Hills": {
        "sub_county": "Kajiado North",
        "microclimate": "Windy highland ridge, cold and dry",
        "coords_str": "-1.3750, 36.6500",
        "lat": -1.3750,
        "lon": 36.6500,
    },
    "Mashuru": {
        "sub_county": "Kajiado East",
        "microclimate": "Semi-arid plains, hot and dusty",
        "coords_str": "-2.0800, 36.9500",
        "lat": -2.0800,
        "lon": 36.9500,
    },
    "Loitokitok": {
        "sub_county": "Kajiado South",
        "microclimate": "Kilimanjaro foothills, cool and dry",
        "coords_str": "-2.7300, 37.5100",
        "lat": -2.7300,
        "lon": 37.5100,
    },
    "Shompole": {
        "sub_county": "Kajiado West",
        "microclimate": "Hot lowland, very dry and dusty",
        "coords_str": "-2.0500, 36.0500",
        "lat": -2.0500,
        "lon": 36.0500,
    },
    "Kitengela": {
        "sub_county": "Kajiado East",
        "microclimate": "Urban peri-urban, traffic dust and pollution",
        "coords_str": "-1.5100, 36.9500",
        "lat": -1.5100,
        "lon": 36.9500,
    },
    "Namanga": {
        "sub_county": "Kajiado South",
        "microclimate": "Border town, hot, dry and windy",
        "coords_str": "-2.5500, 36.7900",
        "lat": -2.5500,
        "lon": 36.7900,
    },
    "Isinya": {
        "sub_county": "Kajiado East",
        "microclimate": "Semi-arid plains, dusty",
        "coords_str": "-1.6700, 36.8500",
        "lat": -1.6700,
        "lon": 36.8500,
    },
}

def fetch_live_telemetry(config):
    # Demo telemetry based on location, replace with real API later
    import random
    base_temp = 28.0 if "Hot" in config["microclimate"] else 22.0
    return {
        "temperature": round(base_temp + random.uniform(-2, 2), 1),
        "humidity": round(random.uniform(30, 65), 1),
        "particle_index": round(random.uniform(40, 140), 1),
    }

def calculate_asthma_risk(metrics, config):
    temp = metrics["temperature"]
    hum = metrics["humidity"]
    particle = metrics["particle_index"]
    score = 0
    if particle > 100:
        score += 2
    elif particle > 70:
        score += 1
    if hum < 35:
        score += 1
    if temp > 30:
        score += 1

    if score >= 3:
        return {
            "status": "HIGH RISK",
            "hex": "#D32F2F",
            "precautions": ["Stay indoors if possible", "Use inhaler as prescribed", "Avoid dusty areas", "Wear a mask outdoors"],
        }
    elif score == 2:
        return {
            "status": "MODERATE RISK",
            "hex": "#F57C00",
            "precautions": ["Limit outdoor exercise", "Keep inhaler nearby", "Drink water"],
        }
    else:
        return {
            "status": "LOW RISK",
            "hex": "#388E3C",
            "precautions": ["Air quality is okay", "Continue normal activities"],
        }
