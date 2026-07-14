import math
import csv
import os
from typing import List, Dict, Optional, Tuple

_HERE = os.path.dirname(__file__)
_DATA_PATH = os.path.join(_HERE, "data", "historical_data.csv")

REGION_CENTROIDS = {
    "Namakkal": (11.22, 78.17),
    "Erode": (11.34, 77.72),
    "Salem": (11.66, 78.14),
    "Coimbatore": (11.02, 76.96),
    "Dindigul": (10.36, 77.98),
    "Thanjavur": (10.79, 79.14),
    "Madurai": (9.93, 78.12),
    "Tirunelveli": (8.73, 77.70),
    "Hosur": (12.72, 77.82),
    "Krishnagiri": (12.52, 78.21),
}

PREVENTION_TIPS_EN = {
    "Onion": "Spray Mancozeb 2g/L every 7 days. Ensure proper drainage.",
    "Tomato": "Remove infected leaves. Spray Copper Oxychloride 3g/L.",
    "Chilli": "Use neem oil 5ml/L. Remove curled leaves immediately.",
    "Cotton": "Avoid waterlogging. Apply Trichoderma viride 5g/kg seed.",
    "Turmeric": "Treat seeds with Carbendazim 2g/kg before sowing.",
    "Coconut": "Remove infected fronds. Apply Bordeaux mixture 1%.",
    "Sugarcane": "Use disease-free setts. Apply Carbendazim 1g/L.",
    "Banana": "Use tissue culture plants. Apply Pseudomonas 10g/plant.",
    "Mango": "Spray Sulfur 2g/L during flowering. Prune affected branches.",
    "Paddy": "Maintain proper spacing. Spray Tricyclazole 0.6g/L.",
    "Maize": "Apply Carbofuran 8kg/ha at sowing time.",
    "Groundnut": "Spray Mancozeb 2g/L at 15-day intervals.",
    "Coffee": "Prune for ventilation. Spray Copper fungicide 3g/L.",
    "Cassava": "Use disease-free cuttings. Remove infected plants.",
    "Grapes": "Spray Bordeaux mixture 1% before monsoon.",
    "Guava": "Bag fruits at 2cm size. Remove fallen fruits.",
    "Pomegranate": "Spray Streptocycline 0.5g/L at flowering.",
    "Cabbage": "Remove infected leaves. Apply Metalaxyl 2g/L.",
    "Cauliflower": "Maintain proper spacing. Apply Mancozeb 2g/L.",
    "Carrot": "Practice crop rotation. Remove infected roots.",
    "Tea": "Pluck at proper intervals. Apply Copper fungicide.",
}

PREVENTION_TIPS_TA = {
    "Onion": "ஒவ்வொரு 7 நாட்களுக்கும் மான்கோசெப் 2g/L தெளிக்கவும். நீர் வடிகால் உறுதி செய்யவும்.",
    "Tomato": "பாதிக்கப்பட்ட இலைகளை அகற்றவும். காப்பர் ஆக்ஸிகுளோரைடு 3g/L தெளிக்கவும்.",
    "Chilli": "வேப்ப எண்ணெய் 5ml/L பயன்படுத்தவும். சுருண்ட இலைகளை உடனே அகற்றவும்.",
    "Cotton": "நீர் தேக்கத்தை தவிர்க்கவும். டிரைக்கோடெர்மா 5g/kg விதை நேர்த்தி செய்யவும்.",
    "Turmeric": "விதை நேர்த்திக்கு கார்பென்டாசிம் 2g/kg பயன்படுத்தவும்.",
    "Coconut": "பாதிக்கப்பட்ட ஓலைகளை அகற்றவும். போர்டோ கலவை 1% தெளிக்கவும்.",
    "Sugarcane": "நோயற்ற கரும்புத் தண்டுகளை பயன்படுத்தவும். கார்பென்டாசிம் 1g/L தெளிக்கவும்.",
    "Banana": "திசு வளர்ப்பு செடிகளை பயன்படுத்தவும். சூடோமோனாஸ் 10g/செடி இடவும்.",
    "Mango": "பூக்கும் காலத்தில் கந்தகம் 2g/L தெளிக்கவும். பாதித்த கிளைகளை வெட்டவும்.",
    "Paddy": "சரியான இடைவெளியில் நடவு செய்யவும். டிரைசைக்லசோல் 0.6g/L தெளிக்கவும்.",
    "Maize": "விதைப்பின் போது கார்போஃப்யூரான் 8kg/ha இடவும்.",
    "Groundnut": "15 நாட்கள் இடைவெளியில் மான்கோசெப் 2g/L தெளிக்கவும்.",
    "Coffee": "காற்றோட்டத்திற்காக கத்தரிக்கவும். காப்பர் பூஞ்சைக் கொல்லி 3g/L தெளிக்கவும்.",
    "Grapes": "பருவமழைக்கு முன் போர்டோ கலவை 1% தெளிக்கவும்.",
    "Guava": "2 செமீ அளவில் பழங்களை பை அடைக்கவும். விழுந்த பழங்களை அகற்றவும்.",
}

CROP_ICONS = {
    "Onion": "🧅", "Tomato": "🍅", "Chilli": "🌶️", "Cotton": "🌿",
    "Turmeric": "🟡", "Coconut": "🥥", "Sugarcane": "🎋", "Banana": "🍌",
    "Mango": "🥭", "Paddy": "🌾", "Maize": "🌽", "Groundnut": "🥜",
    "Coffee": "☕", "Cassava": "🌱", "Grapes": "🍇", "Guava": "🍈",
    "Pomegranate": "🍑", "Cabbage": "🥬", "Cauliflower": "🥦", "Carrot": "🥕",
    "Tea": "🍵",
}


def _load_data() -> List[Dict]:
    rows = []
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "region": row["region"],
                "lat": float(row["lat"]),
                "lng": float(row["lng"]),
                "crop": row["crop"],
                "temp_min": float(row["temp_min"]),
                "temp_max": float(row["temp_max"]),
                "humidity_min": float(row["humidity_min"]),
                "humidity_max": float(row["humidity_max"]),
                "rainfall_min": float(row["rainfall_min"]),
                "rainfall_max": float(row["rainfall_max"]),
                "soil_type": row["soil_type"],
                "disease": row["disease"],
                "risk_t_min": float(row["risk_condition_temp_min"]),
                "risk_t_max": float(row["risk_condition_temp_max"]),
                "risk_h_min": float(row["risk_condition_humidity_min"]),
                "risk_h_max": float(row["risk_condition_humidity_max"]),
                "yield": float(row["yield_kg_per_acre"]),
            })
    return rows


def find_region(lat: float, lng: float) -> str:
    nearest = "Namakkal"
    min_dist = float("inf")
    for name, (rl, rn) in REGION_CENTROIDS.items():
        d = (lat - rl) ** 2 + (lng - rn) ** 2
        if d < min_dist:
            min_dist = d
            nearest = name
    return nearest


def score_crop(crop: Dict, temp: float, humidity: float, rainfall: float, soil_moisture: float) -> float:
    score = 100.0
    if temp < crop["temp_min"]:
        score -= (crop["temp_min"] - temp) * 2.0
    if temp > crop["temp_max"]:
        score -= (temp - crop["temp_max"]) * 2.0
    if humidity < crop["humidity_min"]:
        score -= (crop["humidity_min"] - humidity) * 1.5
    if humidity > crop["humidity_max"]:
        score -= (humidity - crop["humidity_max"]) * 1.5
    if rainfall > 0:
        if rainfall < crop["rainfall_min"]:
            score -= (crop["rainfall_min"] - rainfall) * 0.5
        if rainfall > crop["rainfall_max"]:
            score -= (rainfall - crop["rainfall_max"]) * 0.5
    if soil_moisture > 0:
        if soil_moisture < 30:
            score -= 5
        elif soil_moisture > 80:
            score -= 3
    return max(0.0, min(100.0, score))


def calculate_risk(crop: Dict, temp: float, humidity: float) -> Tuple[str, float]:
    t_risk = temp >= crop["risk_t_min"] and temp <= crop["risk_t_max"]
    h_risk = humidity >= crop["risk_h_min"] and humidity <= crop["risk_h_max"]
    t_partial = (temp >= crop["risk_t_min"] - 2 and temp <= crop["risk_t_max"] + 2)
    h_partial = (humidity >= crop["risk_h_min"] - 5 and humidity <= crop["risk_h_max"] + 5)

    if t_risk and h_risk:
        return ("High", 0.85)
    elif (t_risk and h_partial) or (h_risk and t_partial) or (t_partial and h_partial):
        return ("Medium", 0.50)
    else:
        return ("Low", 0.15)


def predict(
    lat: float,
    lng: float,
    temp: float,
    humidity: float,
    rainfall: float = 0,
    soil_moisture: float = 0,
) -> Dict:
    region = find_region(lat, lng)
    all_data = _load_data()

    region_data = [d for d in all_data if d["region"] == region]
    if not region_data:
        region_data = all_data

    scored = []
    for crop_data in region_data:
        s = score_crop(crop_data, temp, humidity, rainfall, soil_moisture)
        risk_level, risk_conf = calculate_risk(crop_data, temp, humidity)
        scored.append((s, risk_level, risk_conf, crop_data))

    scored.sort(key=lambda x: x[0], reverse=True)

    if not scored:
        return {
            "recommended_crop": "Unknown",
            "disease_name": "None",
            "disease_risk": "Low",
            "confidence": 0,
            "prevention_tips_en": "Unable to analyze.",
            "prevention_tips_ta": "பகுப்பாய்வு முடியவில்லை.",
            "region": region,
        }

    best_score, best_risk, best_risk_conf, best_crop = scored[0]
    normalized_conf = best_score / 100.0

    return {
        "recommended_crop": best_crop["crop"],
        "recommended_crop_icon": CROP_ICONS.get(best_crop["crop"], "🌱"),
        "disease_name": best_crop["disease"] if best_risk != "Low" else "None",
        "disease_risk": best_risk,
        "confidence": round(normalized_conf, 2),
        "risk_confidence": round(best_risk_conf, 2),
        "temperature": temp,
        "humidity": humidity,
        "rainfall": rainfall,
        "soil_moisture": soil_moisture,
        "region": region,
        "soil_type": best_crop["soil_type"],
        "avg_yield": best_crop["yield"],
        "prevention_tips_en": PREVENTION_TIPS_EN.get(best_crop["crop"], "Maintain regular monitoring."),
        "prevention_tips_ta": PREVENTION_TIPS_TA.get(best_crop["crop"], "தவறாமல் கண்காணிக்கவும்."),
        "alternatives": [
            {
                "crop": s[3]["crop"],
                "suitability": round(s[0], 1),
                "risk": s[1],
                "icon": CROP_ICONS.get(s[3]["crop"], "🌱"),
            }
            for s in scored[1:4]
        ],
    }


def get_crops_for_location(lat: float, lng: float) -> List[Dict]:
    region = find_region(lat, lng)
    all_data = _load_data()
    region_data = [d for d in all_data if d["region"] == region]
    seen = set()
    result = []
    for d in region_data:
        if d["crop"] not in seen:
            seen.add(d["crop"])
            result.append({
                "name": d["crop"],
                "icon": CROP_ICONS.get(d["crop"], "🌱"),
                "soil_type": d["soil_type"],
                "disease": d["disease"],
                "avg_yield": d["yield"],
                "region": region,
            })
    return result
