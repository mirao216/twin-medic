"""
Alert router — détection d'anomalie et recommandations d'intervention.
Seuils médicaux basés sur les protocoles de médecine de combat (TCCC).
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

router = APIRouter()


class Severity(str, Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class VitalsSnapshot(BaseModel):
    heart_rate: float
    spo2: float
    systolic_bp: float
    diastolic_bp: float
    respiratory_rate: float
    temperature: float


class Alert(BaseModel):
    severity: Severity
    parameter: str
    value: float
    threshold: str
    message: str


class Recommendation(BaseModel):
    priority: int
    action: str
    rationale: str


class AlertResponse(BaseModel):
    severity: Severity
    alerts: List[Alert]
    recommendations: List[Recommendation]


# Seuils médicaux TCCC (Tactical Combat Casualty Care)
THRESHOLDS = {
    "heart_rate":         {"warning": (50, 110), "critical": (40, 130)},
    "spo2":               {"warning": (94, 100), "critical": (90, 100)},
    "systolic_bp":        {"warning": (90, 140), "critical": (80, 160)},
    "respiratory_rate":   {"warning": (12, 20),  "critical": (10, 30)},
    "temperature":        {"warning": (36.0, 38.0), "critical": (35.0, 40.0)},
}

RECOMMENDATIONS = {
    "spo2_critical":   Recommendation(priority=1, action="Administrer O₂ à haut débit (15 L/min masque haute concentration)", rationale="SpO₂ < 90% → hypoxie sévère"),
    "hr_high":         Recommendation(priority=1, action="Poser une voie veineuse, évaluer choc hémorragique", rationale="Tachycardie > 130 bpm → compensation hypovolémique"),
    "bp_low":          Recommendation(priority=1, action="Remplissage vasculaire 500 ml NaCl 0.9%, position Trendelenburg", rationale="TAS < 80 mmHg → état de choc"),
    "temp_low":        Recommendation(priority=2, action="Couverture thermique, prévenir hypothermie", rationale="T° < 35°C → risque de coagulopathie"),
    "rr_high":         Recommendation(priority=2, action="Évaluer voies aériennes, décompression thoracique si pneumothorax suspecté", rationale="FR > 30 → détresse respiratoire"),
}


@router.post("/check", response_model=AlertResponse)
def check_vitals(vitals: VitalsSnapshot):
    """Analyse les constantes vitales et retourne alertes + recommandations."""
    alerts = []
    recommendations = []
    max_severity = Severity.NORMAL

    def check(param, value):
        t = THRESHOLDS.get(param)
        if not t:
            return
        low_c, high_c = t["critical"]
        low_w, high_w = t["warning"]

        if value < low_c or value > high_c:
            alerts.append(Alert(severity=Severity.CRITICAL, parameter=param, value=value,
                                threshold=f"[{low_c}, {high_c}]",
                                message=f"{param} hors des limites critiques ({value})"))
            return Severity.CRITICAL
        elif value < low_w or value > high_w:
            alerts.append(Alert(severity=Severity.WARNING, parameter=param, value=value,
                                threshold=f"[{low_w}, {high_w}]",
                                message=f"{param} hors des limites normales ({value})"))
            return Severity.WARNING
        return Severity.NORMAL

    severities = [
        check("heart_rate", vitals.heart_rate),
        check("spo2", vitals.spo2),
        check("systolic_bp", vitals.systolic_bp),
        check("respiratory_rate", vitals.respiratory_rate),
        check("temperature", vitals.temperature),
    ]

    if Severity.CRITICAL in severities:
        max_severity = Severity.CRITICAL
    elif Severity.WARNING in severities:
        max_severity = Severity.WARNING

    # Recommandations selon les alertes
    if vitals.spo2 < 90:
        recommendations.append(RECOMMENDATIONS["spo2_critical"])
    if vitals.heart_rate > 130:
        recommendations.append(RECOMMENDATIONS["hr_high"])
    if vitals.systolic_bp < 80:
        recommendations.append(RECOMMENDATIONS["bp_low"])
    if vitals.temperature < 35:
        recommendations.append(RECOMMENDATIONS["temp_low"])
    if vitals.respiratory_rate > 30:
        recommendations.append(RECOMMENDATIONS["rr_high"])

    recommendations.sort(key=lambda r: r.priority)

    return AlertResponse(severity=max_severity, alerts=alerts, recommendations=recommendations)
