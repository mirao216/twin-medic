"""
Predict router — prédiction des constantes vitales.
À compléter avec le vrai modèle LSTM une fois entraîné.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

router = APIRouter()


class VitalsInput(BaseModel):
    heart_rate: List[float]       # Historique FC (dernières N mesures)
    spo2: List[float]
    systolic_bp: List[float]
    respiratory_rate: List[float]
    temperature: List[float]
    horizon_minutes: int = 10     # Horizon de prédiction


class VitalsPrediction(BaseModel):
    heart_rate: float
    spo2: float
    systolic_bp: float
    respiratory_rate: float
    temperature: float
    confidence: float
    horizon_minutes: int


@router.post("/vitals", response_model=VitalsPrediction)
def predict_vitals(data: VitalsInput):
    """
    Prédit les constantes vitales dans X minutes.
    TODO: Remplacer la logique de démo par le vrai modèle LSTM.
    """
    import random

    # Placeholder : moyenne + légère dérive (à remplacer par LSTM)
    return VitalsPrediction(
        heart_rate=round(sum(data.heart_rate) / len(data.heart_rate) + random.uniform(-5, 5), 1),
        spo2=round(sum(data.spo2) / len(data.spo2) + random.uniform(-2, 0), 1),
        systolic_bp=round(sum(data.systolic_bp) / len(data.systolic_bp) + random.uniform(-5, 5), 1),
        respiratory_rate=round(sum(data.respiratory_rate) / len(data.respiratory_rate) + random.uniform(-2, 2), 1),
        temperature=round(sum(data.temperature) / len(data.temperature) + random.uniform(-0.3, 0.3), 1),
        confidence=round(random.uniform(0.75, 0.95), 2),
        horizon_minutes=data.horizon_minutes,
    )
