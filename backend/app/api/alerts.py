from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select, desc
from app.db.connection import get_session
from app.db.models import Alert
from app.schemas.schemas import AlertListResponse, RiskScoreResponse

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])

@router.get("/", response_model=AlertListResponse)
def list_alerts(session: Session = Depends(get_session)):
    alerts = session.exec(
        select(Alert).order_by(desc(Alert.timestamp))
    ).all()
    return {"alerts": alerts}

@router.get("/risk-score", response_model=RiskScoreResponse)
def get_risk_score(request: Request):
    predictor = request.app.state.shortfall_predictor
    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")
        
    score = predictor.get_risk_score()
    return score
