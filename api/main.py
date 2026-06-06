from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import stream, predict, alert

app = FastAPI(
    title="Twin-Medic API",
    description="Jumeau Numérique IA du combattant — CRM DefHack 2026",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stream.router, prefix="/stream", tags=["Stream"])
app.include_router(predict.router, prefix="/predict", tags=["Prediction"])
app.include_router(alert.router, prefix="/alert", tags=["Alertes"])


@app.get("/health", tags=["Status"])
def health():
    return {"status": "ok", "service": "Twin-Medic API"}
