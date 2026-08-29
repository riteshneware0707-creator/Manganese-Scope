from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import date, datetime

class ReserveZone(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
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

class ProductionRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    date: date
    actual_tonnage: float
    target_tonnage: float
    grade_pct: float
    equipment_hours: float
    weather_impact_score: float
    shift_count: int
    notes: Optional[str] = None

class EquipmentStatus(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    equipment_type: str
    status: str
    utilization_pct: float
    hours_today: float
    fuel_level_pct: float
    last_maintenance_date: date

class WeatherData(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    date: date
    rainfall_mm: float
    temperature_c: float
    humidity_pct: float
    wind_speed_kmh: float
    weather_condition: str

class Alert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    severity: str
    title: str
    description: str
    root_cause: str
    timestamp: datetime
    impact_tons: float
    impact_days: int
    impact_revenue: float
    resolved: bool = False

class Recommendation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    category: str
    priority: int
    impact_estimate: str
    status: str
    created_at: datetime
