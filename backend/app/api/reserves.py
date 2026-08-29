from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select
from app.db.connection import get_session
from app.db.models import ReserveZone
from app.schemas.schemas import ReserveListResponse, ReserveZoneResponse, HeatmapResponse
from app.data.sample_data_generator import generate_all_heatmaps, REGIONS
import numpy as np

router = APIRouter(prefix="/api/reserves", tags=["Reserves"])

@router.get("/", response_model=ReserveListResponse)
def list_reserve_zones(session: Session = Depends(get_session)):
    zones = session.exec(select(ReserveZone)).all()
    total_tonnage = sum(z.estimated_tonnage_mt for z in zones)
    return {"zones": zones, "total_estimated_tonnage": total_tonnage}

@router.get("/regions")
def list_regions():
    """Returns metadata for all mining regions (for frontend map centering)."""
    return {
        "regions": {
            k: {"name": v["name"], "center": [v["center_lat"], v["center_lon"]], "bounds": [v["lat_range"], v["lon_range"]]}
            for k, v in REGIONS.items()
        }
    }

@router.get("/heatmap", response_model=HeatmapResponse)
def get_heatmap(request: Request):
    identifier = request.app.state.reserve_identifier
    if not identifier or not identifier.model:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # Generate multi-region heatmap grid (all 5 mining belts)
    raw_grid = generate_all_heatmaps(resolution=16)
    
    # Run each cell through the XGBoost model to get real probabilities
    grid = []
    for cell in raw_grid:
        features = cell.pop("_features")
        prob = identifier.predict(features)
        cell["probability"] = round(prob, 4)
        grid.append(cell)

    return {"grid": grid}

@router.get("/{zone_id}", response_model=ReserveZoneResponse)
def get_zone(zone_id: int, session: Session = Depends(get_session)):
    zone = session.get(ReserveZone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return zone
