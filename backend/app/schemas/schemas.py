from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional, Any

# --- Reserve Schemas ---
class ReserveZoneResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    mn_probability: float
    estimated_tonnage_mt: float
    confidence: float
    geology_type: str
    area_sq_km: float
    elevation_m: float
    rock_type: str
    discovery_date: date

class ReserveListResponse(BaseModel):
    zones: list[ReserveZoneResponse]
    total_estimated_tonnage: float

class HeatmapPoint(BaseModel):
    latitude: float
    longitude: float
    probability: float

class HeatmapResponse(BaseModel):
    grid: list[HeatmapPoint]

# --- Production Schemas ---
class ProductionTodayResponse(BaseModel):
    date: date
    actual_tonnage: float
    target_tonnage: float
    progress_pct: float
    pct_complete: Optional[float] = None
    status: str

class ProductionRecordResponse(BaseModel):
    id: int
    date: date
    actual_tonnage: float
    target_tonnage: float
    grade_pct: float
    equipment_hours: float
    weather_impact_score: float
    shift_count: int

class ProductionHistoryResponse(BaseModel):
    records: list[ProductionRecordResponse]

class ForecastDay(BaseModel):
    date: date
    predicted: float
    lower: float
    upper: float
    target: Optional[float] = 2600.0

class ForecastResponse(BaseModel):
    forecast: list[ForecastDay]
    forecasts: Optional[list[ForecastDay]] = None

class EquipmentResponse(BaseModel):
    id: int
    name: str
    equipment_type: str
    status: str
    utilization_pct: float
    hours_today: float
    fuel_level_pct: float
    last_maintenance_date: date

# --- Alert & Risk Schemas ---
class AlertResponse(BaseModel):
    id: int
    severity: str
    title: str
    description: str
    root_cause: str
    timestamp: datetime
    impact_tons: float
    impact_days: int
    impact_revenue: float
    resolved: bool

class AlertListResponse(BaseModel):
    alerts: list[AlertResponse]

class RiskScoreResponse(BaseModel):
    probability: float
    overall_risk: float
    severity: str
    duration_days: int
    root_cause: str
    root_cause_scores: dict[str, float]
    breakdown: dict[str, int]
    estimated_tons_short: Optional[float] = 0.0

# --- Recommendation Schemas ---
class RecommendationResponse(BaseModel):
    id: Optional[int] = None
    title: str
    description: str
    category: str
    priority: int
    impact_estimate: str
    status: str = "pending"
    created_at: Optional[datetime] = None

class RecommendationListResponse(BaseModel):
    recommendations: list[RecommendationResponse]

class WhatIfRequest(BaseModel):
    scenario_type: Optional[str] = "operational_mitigation"
    action: Optional[str] = "reallocation"
    current_gap_tons: Optional[float] = 1500.0
    excavators: Optional[int] = 0
    delay_blasting_days: Optional[int] = 0
    extra_shift: Optional[bool] = False
    equipment_target: Optional[str] = None
    weather_assumption: Optional[str] = None

class WhatIfResponse(BaseModel):
    original_shortfall: float
    new_shortfall: float
    predicted_recovery_tons: float
    improvement_pct: float
    new_risk_level: str
    confidence: float
    details: Optional[str] = None

# --- Direct ML Endpoint Schemas (For Hackathon Specification) ---
class PredictReservesRequest(BaseModel):
    b4_b2_ratio: float = Field(1.85, description="Sentinel-2 B4/B2 Iron Oxide & Mn index")
    b3_b8_ratio: float = Field(0.68, description="Sentinel-2 B3/B8 Rhodochrosite index")
    ndvi: float = Field(0.26, description="Normalized Difference Vegetation Index (vegetation stress over ore)")
    soil_moisture: float = Field(0.24, description="SMAP Soil Moisture content (0-1)")
    lst: float = Field(36.5, description="MODIS Land Surface Temperature (°C)")
    elevation: float = Field(580.0, description="Elevation in meters")
    rock_type_encoded: int = Field(1, description="0=Sedimentary, 1=Metamorphic (Gondite), 2=Igneous")
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class PredictReservesResponse(BaseModel):
    mn_probability: float
    confidence: float
    estimated_tonnage_mt: float
    classification: str
    features_analyzed: dict[str, Any]
    feature_importance: dict[str, float]

class PredictShortfallRequest(BaseModel):
    forecast_gap_pct: float = Field(15.0, description="Difference percentage between target and baseline production")
    equipment_downtime_hours: float = Field(12.0, description="Total unplanned machine downtime hours in last 24h")
    weather_severity: float = Field(0.65, description="Rainfall/storm impact factor (0.0 to 1.0)")
    days_since_blast: float = Field(3.0, description="Days elapsed since last blasting operation")
    supply_score: float = Field(0.80, description="Supply chain availability index (0.0 to 1.0)")

class PredictShortfallResponse(BaseModel):
    probability: float
    overall_risk: float
    severity: str
    duration_days: int
    root_cause: str
    root_cause_scores: dict[str, float]
    breakdown: dict[str, int]
    estimated_tons_short: float

class RecommendActionsRequest(BaseModel):
    root_cause: Optional[str] = Field("weather", description="weather, equipment, blasting, grade_drop, supply_chain")
    severity: Optional[str] = Field("high", description="low, medium, high, critical")
    current_shortfall_tons: Optional[float] = Field(650.0, description="Current estimated output shortfall")

class RecommendActionsResponse(BaseModel):
    root_cause: str
    severity: str
    recommendations: list[RecommendationResponse]
