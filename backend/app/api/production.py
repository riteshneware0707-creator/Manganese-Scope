from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select, desc
from app.db.connection import get_session
from app.db.models import ProductionRecord, EquipmentStatus
from app.schemas.schemas import (
    ProductionTodayResponse, ProductionHistoryResponse, 
    ForecastResponse, EquipmentResponse
)

router = APIRouter(prefix="/api/production", tags=["Production"])

@router.get("/today", response_model=ProductionTodayResponse)
def get_production_today(session: Session = Depends(get_session)):
    record = session.exec(
        select(ProductionRecord).order_by(desc(ProductionRecord.date))
    ).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="No production records found")
        
    progress = 0.0
    if record.target_tonnage > 0:
        progress = round((record.actual_tonnage / record.target_tonnage) * 100, 1)
        
    status = "on_track"
    if progress < 90:
        status = "behind"
    elif progress > 110:
        status = "ahead"
        
    return {
        "date": record.date,
        "actual_tonnage": record.actual_tonnage,
        "target_tonnage": record.target_tonnage,
        "progress_pct": progress,
        "pct_complete": progress,
        "status": status
    }

@router.get("/history", response_model=ProductionHistoryResponse)
def get_production_history(days: int = 90, session: Session = Depends(get_session)):
    records = session.exec(
        select(ProductionRecord).order_by(desc(ProductionRecord.date)).limit(days)
    ).all()
    # Return chronologically
    return {"records": list(reversed(records))}

@router.post("/forecast", response_model=ForecastResponse)
def generate_forecast(request: Request, days: int = 7):
    forecaster = request.app.state.production_forecaster
    if not forecaster:
        raise HTTPException(status_code=503, detail="Model not loaded")
        
    forecast_data = forecaster.forecast(days=days)
    return {
        "forecast": forecast_data,
        "forecasts": forecast_data
    }

@router.get("/equipment", response_model=list[EquipmentResponse])
def get_equipment_status(session: Session = Depends(get_session)):
    equipment = session.exec(select(EquipmentStatus)).all()
    return equipment
