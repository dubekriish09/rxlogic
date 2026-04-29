"""
FastAPI Application Entry Point.
Provides strict validation and API routing.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from engine import ClinicalEngine

app = FastAPI()
engine = ClinicalEngine()

@app.get("/")
def home():
    return {"status": "API is working"}

# --- Pydantic Data Models ---
class PatientInput(BaseModel):
    age: int
    sex: str
    diet: str
    is_pregnant: bool = False
    is_post_menopausal: bool = False
    conditions: List[str] = []
    medications: List[str] = []
    symptoms: List[str] = []
    hb_level: Optional[float] = None

# --- API Endpoints ---
@app.post("/api/v1/evaluate")
def evaluate_patient(payload: PatientInput):
    try:
        # Convert structured payload into a flat list of feature strings for the engine
        features = []
        
        # Demographics & Diet
        if payload.diet.lower() == "vegan":
            features.append("diet_vegan")
        if payload.is_pregnant:
            features.append("pregnant")
        if payload.is_post_menopausal:
            features.append("post_menopausal")
            
        # Biomarkers
        if payload.hb_level is not None and payload.hb_level < 11.0:
            features.append("hb_low")
            
# 🔴 NEW FIX: Dynamic Mapping for Lists
        # This replaces the hardcoded "if 'Fatigue' in..." blocks.
        # It takes "Renal Calculi", converts to lowercase, replaces space with underscore -> "condition_renal_calculi"
        
        for symptom in payload.symptoms:
            features.append(f"symptom_{symptom.lower().replace(' ', '_')}")
            
        for med in payload.medications:
            features.append(f"med_{med.lower().replace(' ', '_')}")
            
        for condition in payload.conditions:
            features.append(f"condition_{condition.lower().replace(' ', '_')}")
        # Run Engine
        results = engine.evaluate(features)
        
        return {"patient_features_detected": features, "recommendations": results}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))