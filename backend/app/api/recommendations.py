from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select, desc
from app.db.connection import get_session
from app.db.models import Recommendation, Alert, EquipmentStatus
from app.schemas.schemas import RecommendationListResponse, WhatIfRequest, WhatIfResponse

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])

@router.get("/", response_model=RecommendationListResponse)
def list_recommendations(session: Session = Depends(get_session)):
    recs = session.exec(
        select(Recommendation).order_by(desc(Recommendation.created_at))
    ).all()
    return {"recommendations": recs}

@router.post("/generate", response_model=RecommendationListResponse)
def generate_recommendations(request: Request, session: Session = Depends(get_session)):
    engine = request.app.state.recommendation_engine
    
    alerts = session.exec(select(Alert).where(Alert.resolved == False)).all()
    equipment = session.exec(select(EquipmentStatus)).all()
    
    shortfall_result = {
        "root_cause": "weather",
        "severity": "high"
    }
    
    new_recs = engine.generate_recommendations(shortfall_result, alerts, equipment)
    for r in new_recs:
        session.add(r)
    session.commit()
    
    recs = session.exec(
        select(Recommendation).order_by(desc(Recommendation.created_at))
    ).all()
    return {"recommendations": recs}

@router.post("/whatif", response_model=WhatIfResponse)
def run_whatif_scenario(scenario: WhatIfRequest, request: Request):
    engine = request.app.state.recommendation_engine
    result = engine.simulate_whatif(scenario.model_dump())
    return result
