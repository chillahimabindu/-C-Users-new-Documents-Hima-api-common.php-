from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Literal
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="AgriBridge AI", version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

CROPS = [
    {"id":"groundnut","name":"Groundnut / Peanut","scientific":"Arachis hypogaea","telugu":"వేరుశనగ","hindi":"मूंगफली","category":"Oilseed","stages":["Germination","Vegetative","Flowering","Pegging","Pod development","Maturity","Harvest"]},
    {"id":"rice","name":"Rice / Paddy","scientific":"Oryza sativa","telugu":"వరి","hindi":"धान","category":"Cereal","stages":["Nursery","Transplanting","Vegetative","Tillering","Panicle initiation","Flowering","Grain filling","Maturity","Harvest"]},
    {"id":"cotton","name":"Cotton","scientific":"Gossypium hirsutum","telugu":"పత్తి","hindi":"कपास","category":"Fiber crop","stages":["Germination","Seedling","Squaring","Flowering","Boll development","Boll opening","Harvest"]},
    {"id":"tomato","name":"Tomato","scientific":"Solanum lycopersicum","telugu":"టమాటా","hindi":"टमाटर","category":"Vegetable","stages":["Nursery","Transplanting","Vegetative","Flowering","Fruit setting","Fruit development","Ripening","Harvest"]},
    {"id":"chilli","name":"Chilli","scientific":"Capsicum annuum","telugu":"మిరప","hindi":"मिर्च","category":"Vegetable / Spice","stages":["Nursery","Transplanting","Vegetative","Flowering","Fruit setting","Fruit development","Ripening","Harvest"]},
    {"id":"mango","name":"Mango","scientific":"Mangifera indica","telugu":"మామిడి","hindi":"आम","category":"Fruit","stages":["Vegetative flush","Flowering","Fruit set","Fruit development","Maturity","Harvest"]},
]
EXTRA_CROPS = "Wheat|Cereal;Maize|Cereal;Sorghum / Jowar|Cereal;Pearl millet / Bajra|Cereal;Finger millet / Ragi|Cereal;Chickpea / Chana|Pulse;Pigeon pea / Red gram|Pulse;Black gram / Urad|Pulse;Green gram / Moong|Pulse;Soybean|Oilseed;Mustard|Oilseed;Sunflower|Oilseed;Sugarcane|Cash crop;Potato|Vegetable;Onion|Vegetable;Brinjal / Eggplant|Vegetable;Okra / Bhendi|Vegetable;Cabbage|Vegetable;Cucumber|Vegetable;Banana|Fruit;Papaya|Fruit;Guava|Fruit;Pomegranate|Fruit;Grapes|Fruit;Coconut|Plantation;Tea|Plantation;Coffee|Plantation;Cashew|Plantation;Turmeric|Spice;Ginger|Spice;Black pepper|Spice;Cardamom|Spice;Ashwagandha|Medicinal;Aloe vera|Medicinal;Lemongrass|Aromatic;Fodder maize|Fodder;Napier grass|Fodder;Lucerne|Fodder;Bamboo|Agroforestry;Teak|Agroforestry"
for i, row in enumerate(EXTRA_CROPS.split(";")):
    name, category = row.split("|")
    CROPS.append({"id":f"catalog-{i}","name":name,"scientific":"Registry record","telugu":"","hindi":"","category":category,"stages":["Establishment","Vegetative","Development","Maturity","Harvest"]})

class AdvisoryRequest(BaseModel):
    crop_id: str
    stage: str
    latitude: float = 15.735
    longitude: float = 79.27
    description: str = ""

class OutcomeRequest(BaseModel):
    result: Literal["improved", "no_change", "worse"]

@app.get("/")
async def home(): return FileResponse("static/index.html")

@app.get("/api/health")
async def health(): return {"status":"ok","mode":"demo"}

@app.get("/api/crops")
async def crops(q: str = ""):
    q = q.lower().strip()
    return [c for c in CROPS if not q or q in " ".join(map(str,c.values())).lower()]

@app.get("/api/weather")
async def weather(latitude: float = 15.735, longitude: float = 79.27):
    # Intentionally explicit demo fallback: replace with server-side Open-Meteo request in deployment.
    return {"source":"demo","latitude":latitude,"longitude":longitude,"temperature":31,"humidity":76,"wind":8,"rain_probability":78,"soil_moisture":42,"next_window":"Tomorrow, 8 AM–12 PM"}

@app.post("/api/plant/identify")
async def identify_plant(image: UploadFile = File(...)):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(400, "Upload an image file")
    return {"mode":"demo","name":"Groundnut / Peanut","scientific":"Arachis hypogaea","family":"Fabaceae","confidence":91,"alternatives":["Pigeon pea", "Soybean"]}

@app.post("/api/disease/identify")
async def identify_disease(image: UploadFile = File(...)):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(400, "Upload an image file")
    return {"mode":"demo","issue":"Possible Groundnut Leaf Spot","confidence":87,"alternatives":[["Other fungal disease",8],["Nutrient/environmental stress",5]]}

@app.post("/api/advisory/analyze")
async def analyze(payload: AdvisoryRequest):
    crop = next((c for c in CROPS if c["id"] == payload.crop_id), CROPS[0])
    return {"crop":crop["name"],"stage":payload.stage,"confidence":87,"risk":"HIGH","decision":"WAIT","reason":"High probability of rainfall within 24 hours. Re-check the latest forecast before taking time-sensitive action.","next_window":"Tomorrow, 8 AM–12 PM","organic":"Inspect representative plants, maintain field sanitation, and use only locally validated IPM guidance.","chemical":"No verified chemical recommendation is provided in demo mode. Ask an agronomist for locally approved label guidance.","escalate":False}

@app.get("/api/advisory/action-window")
async def action_window(latitude: float, longitude: float, crop: str, crop_stage: str, disease: str = ""):
    return {"decision":"WAIT","risk":"HIGH","reason":"High probability of rainfall","next_window":"Tomorrow morning","recheck_forecast":True}

@app.post("/api/expert/escalate")
async def escalate(payload: AdvisoryRequest):
    return {"case_id":"AG-2026-041","status":"queued","submitted_at":datetime.now(timezone.utc).isoformat()}

@app.post("/api/outcomes")
async def outcome(payload: OutcomeRequest): return {"saved":True,"result":payload.result}
