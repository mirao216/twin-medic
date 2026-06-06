"""
Stream router — flux biométrique temps réel.
Fournit les données du jumeau numérique via WebSocket et SSE.
"""
import asyncio
import json
import random
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse

router = APIRouter()


def generate_vitals(anomaly: bool = False) -> dict:
    """Génère des constantes vitales simulées."""
    if anomaly:
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "heart_rate": round(random.uniform(130, 160), 1),    # Tachycardie
            "spo2": round(random.uniform(82, 89), 1),             # Hypoxie
            "systolic_bp": round(random.uniform(80, 90), 1),      # Hypotension
            "diastolic_bp": round(random.uniform(50, 60), 1),
            "respiratory_rate": round(random.uniform(25, 35), 1), # Tachypnée
            "temperature": round(random.uniform(35.0, 36.0), 1),  # Hypothermie
            "state": "CRITICAL",
        }
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "heart_rate": round(random.uniform(60, 90), 1),
        "spo2": round(random.uniform(95, 100), 1),
        "systolic_bp": round(random.uniform(110, 130), 1),
        "diastolic_bp": round(random.uniform(70, 85), 1),
        "respiratory_rate": round(random.uniform(12, 20), 1),
        "temperature": round(random.uniform(36.5, 37.5), 1),
        "state": "NORMAL",
    }


@router.websocket("/ws")
async def websocket_stream(websocket: WebSocket):
    """WebSocket : pousse les données biométriques toutes les secondes."""
    await websocket.accept()
    try:
        tick = 0
        while True:
            # Simuler une anomalie après 30 secondes
            anomaly = tick > 30 and tick < 45
            vitals = generate_vitals(anomaly=anomaly)
            await websocket.send_text(json.dumps(vitals))
            await asyncio.sleep(1)
            tick += 1
    except WebSocketDisconnect:
        pass


@router.get("/sse")
async def sse_stream():
    """Server-Sent Events : alternative au WebSocket pour le dashboard."""
    async def event_generator():
        tick = 0
        while True:
            anomaly = tick > 30 and tick < 45
            vitals = generate_vitals(anomaly=anomaly)
            yield f"data: {json.dumps(vitals)}\n\n"
            await asyncio.sleep(1)
            tick += 1

    return StreamingResponse(event_generator(), media_type="text/event-stream")
