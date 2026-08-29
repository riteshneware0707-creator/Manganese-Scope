from sqlmodel import Session, select
from datetime import date, timedelta
from app.db.models import ReserveZone, ProductionRecord, EquipmentStatus, WeatherData, Alert, Recommendation
from app.data.sample_data_generator import (
    generate_reserve_zones, generate_weather_data, generate_production_records,
    generate_equipment_status, generate_alerts, generate_recommendations
)

def seed_database(session: Session):
    # Check if data exists
    if session.exec(select(ReserveZone)).first():
        print("Database already seeded.")
        return

    print("Seeding database...")
    
    # 1. Reserve Zones
    zones = generate_reserve_zones()
    for z in zones: session.add(z)
        
    # 2. Weather and Production (730 days)
    start_date = date.today() - timedelta(days=730)
    weather = generate_weather_data(start_date, 730)
    for w in weather: session.add(w)
        
    production = generate_production_records(start_date, 730, weather)
    for p in production: session.add(p)
        
    # 3. Equipment
    equipment = generate_equipment_status()
    for e in equipment: session.add(e)
        
    # 4. Alerts
    alerts = generate_alerts()
    for a in alerts: session.add(a)
        
    # 5. Recommendations
    recs = generate_recommendations()
    for r in recs: session.add(r)
        
    session.commit()
    print("Database seeding complete.")
