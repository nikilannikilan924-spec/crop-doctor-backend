from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from model.engine import predict, get_crops_for_location, find_region, REGION_CENTROIDS

app = FastAPI(
    title="Crop Doctor API",
    description="AI-powered crop recommendation and disease prediction",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    lat: float
    lng: float
    temp: float
    humidity: float
    rainfall: float = 0
    soil_moisture: float = 0


class SensorData(BaseModel):
    latitude: float
    longitude: float
    temperature: float
    humidity: float
    soil_moisture: float = 0
    device_id: str = ""
    signal_strength: int = 0


@app.get("/")
async def root():
    return {
        "app": "Crop Doctor API",
        "version": "1.0.0",
        "endpoints": {
            "predict": "POST /predict",
            "crops": "GET /crops?lat=&lng=",
            "sensor": "POST /sensor",
            "health": "GET /health",
        },
    }


@app.post("/predict")
async def predict_endpoint(req: PredictRequest):
    result = predict(
        lat=req.lat,
        lng=req.lng,
        temp=req.temp,
        humidity=req.humidity,
        rainfall=req.rainfall,
        soil_moisture=req.soil_moisture,
    )
    return result


@app.get("/predict")
async def predict_get(
    lat: float = Query(...),
    lng: float = Query(...),
    temp: float = Query(...),
    humidity: float = Query(...),
    rainfall: float = Query(0),
    soil_moisture: float = Query(0),
):
    return predict(
        lat=lat,
        lng=lng,
        temp=temp,
        humidity=humidity,
        rainfall=rainfall,
        soil_moisture=soil_moisture,
    )


@app.get("/crops")
async def crops_endpoint(
    lat: float = Query(...),
    lng: float = Query(...),
):
    return {
        "region": find_region(lat, lng),
        "crops": get_crops_for_location(lat, lng),
    }


@app.get("/regions")
async def regions_endpoint():
    return {
        "regions": [
            {"name": name, "lat": lat, "lng": lng}
            for name, (lat, lng) in sorted(REGION_CENTROIDS.items())
        ]
    }


@app.post("/sensor")
async def sensor_endpoint(data: SensorData):
    result = predict(
        lat=data.latitude,
        lng=data.longitude,
        temp=data.temperature,
        humidity=data.humidity,
        soil_moisture=data.soil_moisture if data.soil_moisture is not None else 0,
    )
    result["device_id"] = data.device_id
    result["signal_strength"] = data.signal_strength
    return result


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "regions_supported": len(REGION_CENTROIDS),
    }
