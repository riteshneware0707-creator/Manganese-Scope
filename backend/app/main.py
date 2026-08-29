import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from app.config import settings
from app.db.connection import create_db_and_tables, engine, get_session
from app.db.seed import seed_database
from app.db.models import ReserveZone, ProductionRecord, EquipmentStatus, Alert, Recommendation
from app.data.sample_data_generator import export_all_sample_datasets

from app.ml.reserve_identifier import ReserveIdentifier
from app.ml.production_forecaster import ProductionForecaster
from app.ml.shortfall_predictor import ShortfallPredictor
from app.ml.recommendation_engine import RecommendationEngine

from app.api import reserves, production, alerts, recommendations
from app.schemas.schemas import (
    PredictReservesRequest, PredictReservesResponse,
    PredictShortfallRequest, PredictShortfallResponse,
    RecommendActionsRequest, RecommendActionsResponse
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize SQLite Database & Tables
    create_db_and_tables()
    
    with Session(engine) as session:
        seed_database(session)
        zones = session.exec(select(ReserveZone)).all()
        production_data = session.exec(select(ProductionRecord)).all()
        equipment_data = session.exec(select(EquipmentStatus)).all()
        alerts_data = session.exec(select(Alert)).all()

    # 2. Export sample CSV datasets for offline inspection
    try:
        export_all_sample_datasets()
    except Exception as e:
        print(f"Sample data export notice: {e}")

    # 3. Instantiate & Train ML Models
    print("[INFO] Initializing and training ML models...")
    app.state.reserve_identifier = ReserveIdentifier().train(zones)
    app.state.production_forecaster = ProductionForecaster().train(production_data)
    app.state.shortfall_predictor = ShortfallPredictor().train(production_data, equipment_data, alerts_data)
    app.state.recommendation_engine = RecommendationEngine()
    print("[SUCCESS] All 4 ML models trained and saved to disk.")
    
    yield
    print("[INFO] ManganeseScope API shutting down.")

app = FastAPI(
    title="ManganeseScope API — AI-Powered Reserve Identifier & Mining Optimizer",
    description="Full-stack AI platform integrating satellite spectral analysis, time-series forecasting, and shortfall risk prediction for manganese mining.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for hackathon dev simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Dashboard Modular API Routers
app.include_router(reserves.router)
app.include_router(production.router)
app.include_router(alerts.router)
app.include_router(recommendations.router)

# --- Root & Health Check ---
@app.get("/")
def read_root():
    return {
        "name": "ManganeseScope AI API",
        "status": "operational",
        "models": ["ReserveIdentifier (XGBoost/GBDT)", "ProductionForecaster (Prophet/TS)", "ShortfallPredictor (RandomForest)", "RecommendationEngine (Rules/WhatIf)"],
        "docs_url": "/docs",
        "mining_district": "Keonjhar-Bonai Belt, Odisha, India"
    }

# --- Direct ML Endpoints (Hackathon Specification) ---
@app.post("/predict-reserves", response_model=PredictReservesResponse, tags=["ML Endpoints"])
def predict_reserves_direct(req: PredictReservesRequest, request: Request):
    """
    Model 1: Reserve Identifier. Takes satellite spectral indices + geology and predicts manganese presence.
    """
    identifier: ReserveIdentifier = request.app.state.reserve_identifier
    return identifier.predict_detailed(req.model_dump())

@app.post("/predict-shortfall", response_model=PredictShortfallResponse, tags=["ML Endpoints"])
def predict_shortfall_direct(req: PredictShortfallRequest, request: Request):
    """
    Model 3: Shortfall Predictor. Evaluates production gap, equipment downtime, and weather to output risk & root cause.
    """
    predictor: ShortfallPredictor = request.app.state.shortfall_predictor
    features = [
        req.forecast_gap_pct,
        req.equipment_downtime_hours,
        req.weather_severity,
        req.days_since_blast,
        req.supply_score
    ]
    return predictor.predict(features)

@app.post("/recommend-actions", response_model=RecommendActionsResponse, tags=["ML Endpoints"])
def recommend_actions_direct(req: RecommendActionsRequest, request: Request, session: Session = Depends(get_session)):
    """
    Model 4: Corrective Action Recommender. Proposes prioritized mitigations tailored to driving shortfall factors.
    """
    engine_ml: RecommendationEngine = request.app.state.recommendation_engine
    alerts = session.exec(select(Alert).where(Alert.resolved == False)).all()
    equipment = session.exec(select(EquipmentStatus)).all()
    
    shortfall_info = {
        "root_cause": req.root_cause,
        "severity": req.severity
    }
    recs = engine_ml.generate_recommendations(shortfall_info, alerts, equipment)
    return {
        "root_cause": req.root_cause,
        "severity": req.severity,
        "recommendations": recs
    }

# --- WebSocket Streaming for Real-Time Sensor / Alert Updates ---
@app.websocket("/ws")
@app.websocket("/ws/alerts")
async def websocket_alerts_stream(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await asyncio.sleep(25)
            await websocket.send_json({
                "type": "telemetry_heartbeat",
                "status": "online",
                "timestamp": asyncio.get_event_loop().time(),
                "active_mines": 4,
                "pit_status": "normal"
            })
    except Exception:
        pass
