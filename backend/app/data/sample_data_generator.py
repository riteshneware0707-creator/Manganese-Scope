import os
import json
import random
from datetime import date, timedelta, datetime
import pandas as pd
import numpy as np
from app.db.models import (
    ReserveZone, ProductionRecord, EquipmentStatus, WeatherData, Alert, Recommendation
)

# Set deterministic seeds for reproducibility
random.seed(42)
np.random.seed(42)

# ─── Region Definitions ───────────────────────────────────────────────────────
# Each region defines the geographic bounds for heatmap generation and a center
# point for the fault-line spectral simulation.
REGIONS = {
    "odisha": {
        "name": "Keonjhar-Bonai Belt, Odisha",
        "center_lat": 21.62,
        "center_lon": 85.44,
        "lat_range": (21.35, 21.80),
        "lon_range": (85.28, 85.65),
        "fault_slope": 0.9,
        "fault_offset_lat": 21.4,
        "fault_offset_lon": 85.4,
    },
    "jharkhand": {
        "name": "Dhanbad-Hazaribagh Belt, Jharkhand",
        "center_lat": 23.75,
        "center_lon": 85.85,
        "lat_range": (23.55, 23.95),
        "lon_range": (85.65, 86.05),
        "fault_slope": 1.1,
        "fault_offset_lat": 23.6,
        "fault_offset_lon": 85.8,
    },
    "karnataka": {
        "name": "Sandur-Bellary Belt, Karnataka",
        "center_lat": 15.20,
        "center_lon": 76.55,
        "lat_range": (15.00, 15.40),
        "lon_range": (76.35, 76.75),
        "fault_slope": 0.7,
        "fault_offset_lat": 15.1,
        "fault_offset_lon": 76.5,
    },
    "chhattisgarh": {
        "name": "Balaghat-Rajnandgaon Belt, Chhattisgarh",
        "center_lat": 21.35,
        "center_lon": 81.60,
        "lat_range": (21.15, 21.55),
        "lon_range": (81.40, 81.80),
        "fault_slope": 1.0,
        "fault_offset_lat": 21.25,
        "fault_offset_lon": 81.55,
    },
    "rajasthan": {
        "name": "Udaipur-Khetri Belt, Rajasthan",
        "center_lat": 24.58,
        "center_lon": 73.68,
        "lat_range": (24.38, 24.78),
        "lon_range": (73.48, 73.88),
        "fault_slope": 0.8,
        "fault_offset_lat": 24.5,
        "fault_offset_lon": 73.6,
    },
}


def generate_reserve_zones() -> list[ReserveZone]:
    """
    Generates manganese reserve zones across 5 Indian mining belts:
    - Keonjhar-Bonai Belt, Odisha (20 zones — historically richest)
    - Dhanbad-Hazaribagh Belt, Jharkhand (10 zones)
    - Sandur-Bellary Belt, Karnataka (10 zones)
    - Balaghat-Rajnandgaon Belt, Chhattisgarh (8 zones)
    - Udaipur-Khetri Belt, Rajasthan (7 zones)
    """
    zones = []
    zone_specs = [
        # ── Odisha: Keonjhar-Bonai Belt ──────────────────────────────
        {"name": "Joda East", "region": "odisha", "lat": 21.61, "lon": 85.43, "prob": 0.94, "tonnage": 42.5, "conf": 0.96, "geology": "manganiferous", "rock": "metamorphic", "elev": 580},
        {"name": "Barbil Central", "region": "odisha", "lat": 21.65, "lon": 85.39, "prob": 0.91, "tonnage": 38.0, "conf": 0.94, "geology": "gondite", "rock": "metamorphic", "elev": 520},
        {"name": "Koira North", "region": "odisha", "lat": 21.54, "lon": 85.32, "prob": 0.88, "tonnage": 29.5, "conf": 0.91, "geology": "manganiferous", "rock": "sedimentary", "elev": 610},
        {"name": "Gurundia Ridge", "region": "odisha", "lat": 21.48, "lon": 85.35, "prob": 0.76, "tonnage": 18.2, "conf": 0.85, "geology": "laterite", "rock": "sedimentary", "elev": 640},
        {"name": "Bamebari Main", "region": "odisha", "lat": 21.57, "lon": 85.46, "prob": 0.89, "tonnage": 31.4, "conf": 0.92, "geology": "gondite", "rock": "metamorphic", "elev": 550},
        {"name": "Jajang Extension", "region": "odisha", "lat": 21.67, "lon": 85.42, "prob": 0.82, "tonnage": 22.0, "conf": 0.88, "geology": "iron_formation", "rock": "sedimentary", "elev": 490},
        {"name": "Romapahari Sector", "region": "odisha", "lat": 21.45, "lon": 85.52, "prob": 0.68, "tonnage": 12.5, "conf": 0.79, "geology": "khondalite", "rock": "metamorphic", "elev": 690},
        {"name": "Kasia Block", "region": "odisha", "lat": 21.63, "lon": 85.41, "prob": 0.93, "tonnage": 45.0, "conf": 0.95, "geology": "manganiferous", "rock": "metamorphic", "elev": 540},
        {"name": "Katamati South", "region": "odisha", "lat": 21.59, "lon": 85.37, "prob": 0.85, "tonnage": 26.8, "conf": 0.89, "geology": "gondite", "rock": "metamorphic", "elev": 560},
        {"name": "Thakurani Top", "region": "odisha", "lat": 21.68, "lon": 85.45, "prob": 0.87, "tonnage": 34.0, "conf": 0.90, "geology": "iron_formation", "rock": "sedimentary", "elev": 720},
        {"name": "Nuagaon West", "region": "odisha", "lat": 21.51, "lon": 85.44, "prob": 0.72, "tonnage": 15.6, "conf": 0.82, "geology": "laterite", "rock": "sedimentary", "elev": 510},
        {"name": "Bolani Valley", "region": "odisha", "lat": 21.72, "lon": 85.38, "prob": 0.84, "tonnage": 28.5, "conf": 0.88, "geology": "iron_formation", "rock": "sedimentary", "elev": 630},
        {"name": "Banspani Pocket", "region": "odisha", "lat": 21.58, "lon": 85.50, "prob": 0.79, "tonnage": 19.3, "conf": 0.84, "geology": "laterite", "rock": "metamorphic", "elev": 480},
        {"name": "Guali Prospect", "region": "odisha", "lat": 21.70, "lon": 85.31, "prob": 0.74, "tonnage": 16.7, "conf": 0.81, "geology": "khondalite", "rock": "metamorphic", "elev": 590},
        {"name": "Deojhar Hills", "region": "odisha", "lat": 21.75, "lon": 85.48, "prob": 0.65, "tonnage": 11.2, "conf": 0.75, "geology": "laterite", "rock": "igneous", "elev": 670},
        {"name": "Tiringpahar Pit", "region": "odisha", "lat": 21.62, "lon": 85.48, "prob": 0.90, "tonnage": 36.5, "conf": 0.93, "geology": "manganiferous", "rock": "metamorphic", "elev": 530},
        {"name": "Unchabali Slope", "region": "odisha", "lat": 21.53, "lon": 85.49, "prob": 0.71, "tonnage": 14.8, "conf": 0.80, "geology": "laterite", "rock": "sedimentary", "elev": 505},
        {"name": "Khandbandh Apex", "region": "odisha", "lat": 21.66, "lon": 85.47, "prob": 0.86, "tonnage": 27.2, "conf": 0.89, "geology": "gondite", "rock": "metamorphic", "elev": 605},
        {"name": "Palasapanga Low", "region": "odisha", "lat": 21.43, "lon": 85.58, "prob": 0.58, "tonnage": 8.4, "conf": 0.72, "geology": "khondalite", "rock": "metamorphic", "elev": 460},
        {"name": "Jhumpura Plain", "region": "odisha", "lat": 21.38, "lon": 85.62, "prob": 0.45, "tonnage": 5.2, "conf": 0.64, "geology": "laterite", "rock": "sedimentary", "elev": 430},

        # ── Jharkhand: Dhanbad-Hazaribagh Belt ───────────────────────
        {"name": "Jharia Coal-Mn Seam", "region": "jharkhand", "lat": 23.75, "lon": 85.90, "prob": 0.89, "tonnage": 35.0, "conf": 0.92, "geology": "manganiferous", "rock": "sedimentary", "elev": 220},
        {"name": "Hazaribagh West Block", "region": "jharkhand", "lat": 23.80, "lon": 85.78, "prob": 0.72, "tonnage": 18.5, "conf": 0.82, "geology": "iron_formation", "rock": "metamorphic", "elev": 380},
        {"name": "Giridih Ridge", "region": "jharkhand", "lat": 23.68, "lon": 85.98, "prob": 0.81, "tonnage": 24.0, "conf": 0.87, "geology": "gondite", "rock": "metamorphic", "elev": 290},
        {"name": "Singhbhum North Pit", "region": "jharkhand", "lat": 23.82, "lon": 85.70, "prob": 0.85, "tonnage": 28.5, "conf": 0.90, "geology": "manganiferous", "rock": "metamorphic", "elev": 340},
        {"name": "Tundi Prospect", "region": "jharkhand", "lat": 23.62, "lon": 86.02, "prob": 0.67, "tonnage": 12.0, "conf": 0.78, "geology": "laterite", "rock": "sedimentary", "elev": 260},
        {"name": "Topchanchi Extension", "region": "jharkhand", "lat": 23.72, "lon": 85.82, "prob": 0.78, "tonnage": 21.5, "conf": 0.85, "geology": "gondite", "rock": "metamorphic", "elev": 310},
        {"name": "Bagodar Low-Grade", "region": "jharkhand", "lat": 23.85, "lon": 85.75, "prob": 0.55, "tonnage": 9.0, "conf": 0.70, "geology": "khondalite", "rock": "metamorphic", "elev": 360},
        {"name": "Chandrapura Block", "region": "jharkhand", "lat": 23.78, "lon": 85.88, "prob": 0.83, "tonnage": 26.0, "conf": 0.88, "geology": "manganiferous", "rock": "sedimentary", "elev": 250},
        {"name": "Koderma South", "region": "jharkhand", "lat": 23.65, "lon": 85.72, "prob": 0.60, "tonnage": 10.5, "conf": 0.73, "geology": "laterite", "rock": "igneous", "elev": 390},
        {"name": "Itarhi Ridge", "region": "jharkhand", "lat": 23.70, "lon": 85.68, "prob": 0.70, "tonnage": 15.0, "conf": 0.80, "geology": "iron_formation", "rock": "sedimentary", "elev": 320},

        # ── Karnataka: Sandur-Bellary Belt ───────────────────────────
        {"name": "Sandur Manganese Quarry", "region": "karnataka", "lat": 15.22, "lon": 76.56, "prob": 0.92, "tonnage": 38.0, "conf": 0.94, "geology": "manganiferous", "rock": "metamorphic", "elev": 480},
        {"name": "Bellary North Block", "region": "karnataka", "lat": 15.30, "lon": 76.48, "prob": 0.85, "tonnage": 30.0, "conf": 0.90, "geology": "gondite", "rock": "metamorphic", "elev": 450},
        {"name": "Hospet Ridge", "region": "karnataka", "lat": 15.18, "lon": 76.62, "prob": 0.79, "tonnage": 22.0, "conf": 0.86, "geology": "iron_formation", "rock": "sedimentary", "elev": 520},
        {"name": "Donimalai Pit", "region": "karnataka", "lat": 15.25, "lon": 76.52, "prob": 0.90, "tonnage": 35.5, "conf": 0.93, "geology": "manganiferous", "rock": "metamorphic", "elev": 500},
        {"name": "Anantapur Extension", "region": "karnataka", "lat": 15.10, "lon": 76.68, "prob": 0.65, "tonnage": 11.0, "conf": 0.76, "geology": "laterite", "rock": "sedimentary", "elev": 560},
        {"name": "Kudligi Sector", "region": "karnataka", "lat": 15.35, "lon": 76.42, "prob": 0.73, "tonnage": 17.5, "conf": 0.82, "geology": "gondite", "rock": "metamorphic", "elev": 430},
        {"name": "Raichur Low-Grade", "region": "karnataka", "lat": 15.08, "lon": 76.58, "prob": 0.52, "tonnage": 7.5, "conf": 0.68, "geology": "laterite", "rock": "igneous", "elev": 400},
        {"name": "Sandur East Prospect", "region": "karnataka", "lat": 15.20, "lon": 76.60, "prob": 0.82, "tonnage": 25.0, "conf": 0.88, "geology": "manganiferous", "rock": "metamorphic", "elev": 470},
        {"name": "Hagaribommanahalli", "region": "karnataka", "lat": 15.32, "lon": 76.50, "prob": 0.68, "tonnage": 13.0, "conf": 0.78, "geology": "khondalite", "rock": "metamorphic", "elev": 510},
        {"name": "Siruguppa Block", "region": "karnataka", "lat": 15.38, "lon": 76.45, "prob": 0.58, "tonnage": 9.5, "conf": 0.72, "geology": "iron_formation", "rock": "sedimentary", "elev": 440},

        # ── Chhattisgarh: Balaghat-Rajnandgaon Belt ──────────────────
        {"name": "Balaghat Main Quarry", "region": "chhattisgarh", "lat": 21.35, "lon": 81.62, "prob": 0.93, "tonnage": 40.0, "conf": 0.95, "geology": "manganiferous", "rock": "metamorphic", "elev": 350},
        {"name": "Rajnandgaon East", "region": "chhattisgarh", "lat": 21.30, "lon": 81.70, "prob": 0.82, "tonnage": 25.0, "conf": 0.88, "geology": "gondite", "rock": "metamorphic", "elev": 310},
        {"name": "Chhindwara Ridge", "region": "chhattisgarh", "lat": 21.42, "lon": 81.52, "prob": 0.86, "tonnage": 29.0, "conf": 0.90, "geology": "manganiferous", "rock": "sedimentary", "elev": 380},
        {"name": "Katangi Sector", "region": "chhattisgarh", "lat": 21.48, "lon": 81.68, "prob": 0.74, "tonnage": 18.0, "conf": 0.83, "geology": "laterite", "rock": "sedimentary", "elev": 290},
        {"name": "Laheri Prospect", "region": "chhattisgarh", "lat": 21.25, "lon": 81.58, "prob": 0.77, "tonnage": 20.0, "conf": 0.84, "geology": "gondite", "rock": "metamorphic", "elev": 340},
        {"name": "Nagpur Border Block", "region": "chhattisgarh", "lat": 21.38, "lon": 81.48, "prob": 0.68, "tonnage": 14.0, "conf": 0.79, "geology": "khondalite", "rock": "metamorphic", "elev": 360},
        {"name": "Kawardha Low-Grade", "region": "chhattisgarh", "lat": 21.20, "lon": 81.75, "prob": 0.50, "tonnage": 7.0, "conf": 0.66, "geology": "laterite", "rock": "igneous", "elev": 280},
        {"name": "Bamra High-Grade", "region": "chhattisgarh", "lat": 21.45, "lon": 81.65, "prob": 0.88, "tonnage": 32.0, "conf": 0.91, "geology": "manganiferous", "rock": "metamorphic", "elev": 330},

        # ── Rajasthan: Udaipur-Khetri Belt ───────────────────────────
        {"name": "Khetri Copper-Mn Zone", "region": "rajasthan", "lat": 24.62, "lon": 73.68, "prob": 0.87, "tonnage": 30.0, "conf": 0.90, "geology": "manganiferous", "rock": "metamorphic", "elev": 500},
        {"name": "Udaipur South Prospect", "region": "rajasthan", "lat": 24.55, "lon": 73.72, "prob": 0.80, "tonnage": 23.0, "conf": 0.86, "geology": "gondite", "rock": "metamorphic", "elev": 550},
        {"name": "Rajsamand Ridge", "region": "rajasthan", "lat": 24.48, "lon": 73.80, "prob": 0.75, "tonnage": 18.0, "conf": 0.83, "geology": "iron_formation", "rock": "sedimentary", "elev": 580},
        {"name": "Bhilwara Block", "region": "rajasthan", "lat": 24.70, "lon": 73.58, "prob": 0.71, "tonnage": 15.0, "conf": 0.80, "geology": "khondalite", "rock": "metamorphic", "elev": 430},
        {"name": "Chittorgarh Low-Grade", "region": "rajasthan", "lat": 24.52, "lon": 73.62, "prob": 0.55, "tonnage": 8.5, "conf": 0.70, "geology": "laterite", "rock": "sedimentary", "elev": 470},
        {"name": "Jhunjhunu Prospect", "region": "rajasthan", "lat": 24.75, "lon": 73.52, "prob": 0.62, "tonnage": 11.0, "conf": 0.74, "geology": "gondite", "rock": "igneous", "elev": 420},
        {"name": "Nagaur Extension", "region": "rajasthan", "lat": 24.45, "lon": 73.75, "prob": 0.68, "tonnage": 13.5, "conf": 0.78, "geology": "manganiferous", "rock": "metamorphic", "elev": 510},
    ]

    for i, spec in enumerate(zone_specs):
        zones.append(ReserveZone(
            name=spec["name"],
            latitude=spec["lat"],
            longitude=spec["lon"],
            mn_probability=spec["prob"],
            estimated_tonnage_mt=spec["tonnage"],
            confidence=spec["conf"],
            geology_type=spec["geology"],
            area_sq_km=round(float(spec["tonnage"] * 0.28 + random.uniform(0.5, 2.0)), 2),
            elevation_m=float(spec["elev"]),
            rock_type=spec["rock"],
            discovery_date=date(2012 + (i % 11), ((i * 3) % 12) + 1, ((i * 7) % 27) + 1)
        ))
    return zones


# ─── Heatmap Generation ───────────────────────────────────────────────────────

def generate_heatmap_grid(
    region_key: str = "odisha",
    resolution: int = 20,
) -> list[dict]:
    """
    Generates a 2D spatial grid of manganese probability values for a single
    mining region. Uses the trained ReserveIdentifier model (passed at call time).
    """
    if region_key not in REGIONS:
        raise ValueError(f"Unknown region: {region_key}. Available: {list(REGIONS.keys())}")

    region = REGIONS[region_key]
    lat_range = region["lat_range"]
    lon_range = region["lon_range"]
    center_lat = region["center_lat"]
    center_lon = region["center_lon"]
    fault_slope = region["fault_slope"]
    fault_lat0 = region["fault_offset_lat"]
    fault_lon0 = region["fault_offset_lon"]

    grid = []
    lat_step = (lat_range[1] - lat_range[0]) / resolution
    lon_step = (lon_range[1] - lon_range[0]) / resolution

    for i in range(resolution):
        for j in range(resolution):
            lat = lat_range[0] + i * lat_step
            lon = lon_range[0] + j * lon_step

            dist_center = np.sqrt((lat - center_lat) ** 2 + (lon - center_lon) ** 2)
            fault_line_factor = np.exp(-abs((lat - fault_lat0) - fault_slope * (lon - fault_lon0)) * 8)

            b4_b2 = 1.2 + 0.9 * fault_line_factor + np.sin(lat * 30) * 0.15
            b3_b8 = 1.1 - 0.4 * fault_line_factor
            ndvi = 0.55 - 0.25 * fault_line_factor
            moisture = 0.35 - 0.10 * fault_line_factor
            lst = 30.0 + 8.0 * fault_line_factor
            elevation = 500.0 + 150.0 * np.cos(lon * 20)
            rock_type = 1 if fault_line_factor > 0.4 else 0

            grid.append({
                "latitude": round(lat, 5),
                "longitude": round(lon, 5),
                "probability": 0.0,  # placeholder — model.predict fills this in
                "_features": [b4_b2, b3_b8, ndvi, moisture, lst, elevation, rock_type],
            })

    return grid


def generate_all_heatmaps(resolution: int = 16) -> list[dict]:
    """
    Generates concatenated heatmap grids for all 5 mining regions.
    Each grid cell carries latitude, longitude, and probability.
    """
    all_points = []
    for region_key in REGIONS:
        grid = generate_heatmap_grid(region_key, resolution)
        all_points.extend(grid)
    return all_points


# ─── Training Data ────────────────────────────────────────────────────────────

def generate_synthetic_spectral_dataset(n_samples: int = 500) -> pd.DataFrame:
    """
    Generates synthetic satellite + geological feature data with realistic physical correlations:
    1. B4/B2 Ratio (Fe/Mn absorption proxy): Higher in manganese rich zones (1.4 - 2.2).
    2. B3/B8 Ratio (Rhodochrosite index): Lower in heavy Mn oxide / rhodochrosite presence (0.5 - 0.9).
    3. NDVI (Vegetation Stress): Lower over mineral outcrops due to Mn/metal phyto-toxicity (0.15 - 0.40).
    4. Soil Moisture (SMAP): Optimal intermediate moisture (0.18 - 0.32) enhances dielectric spectral contrast.
    5. LST (Land Surface Temp): Slightly higher (32 - 42°C) due to lower vegetation and darker rock albedo.
    6. Geology & Rock Type: Gondite and Manganiferous formations have highest base probability.
    """
    np.random.seed(42)

    is_reserve = np.random.binomial(1, 0.45, n_samples)

    b4_b2 = np.where(is_reserve == 1,
                     np.random.normal(1.85, 0.25, n_samples),
                     np.random.normal(1.10, 0.20, n_samples))

    b3_b8 = np.where(is_reserve == 1,
                     np.random.normal(0.68, 0.12, n_samples),
                     np.random.normal(1.15, 0.18, n_samples))

    ndvi = np.where(is_reserve == 1,
                    np.random.normal(0.26, 0.08, n_samples),
                    np.random.normal(0.58, 0.12, n_samples))

    soil_moisture = np.where(is_reserve == 1,
                             np.random.normal(0.24, 0.05, n_samples),
                             np.random.normal(0.38, 0.10, n_samples))

    lst = np.where(is_reserve == 1,
                   np.random.normal(36.5, 3.0, n_samples),
                   np.random.normal(29.0, 4.0, n_samples))

    elevation = np.random.uniform(400, 750, n_samples)
    rock_type_encoded = np.where(is_reserve == 1,
                                 np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
                                 np.random.choice([0, 1, 2], n_samples, p=[0.4, 0.2, 0.4]))

    b4_b2 = np.clip(b4_b2, 0.5, 3.0)
    b3_b8 = np.clip(b3_b8, 0.2, 2.0)
    ndvi = np.clip(ndvi, 0.05, 0.90)
    soil_moisture = np.clip(soil_moisture, 0.05, 0.60)
    lst = np.clip(lst, 18.0, 50.0)

    prob = 1.0 / (1.0 + np.exp(-(
        1.8 * (b4_b2 - 1.3) -
        2.2 * (b3_b8 - 0.9) -
        3.0 * (ndvi - 0.4) +
        0.05 * (lst - 30.0) +
        0.8 * (rock_type_encoded == 1).astype(float)
    )))
    prob = np.clip(prob, 0.05, 0.98)

    df = pd.DataFrame({
        "b4_b2_ratio": np.round(b4_b2, 3),
        "b3_b8_ratio": np.round(b3_b8, 3),
        "ndvi": np.round(ndvi, 3),
        "soil_moisture": np.round(soil_moisture, 3),
        "lst": np.round(lst, 1),
        "elevation": np.round(elevation, 1),
        "rock_type_encoded": rock_type_encoded,
        "is_reserve": is_reserve,
        "mn_probability": np.round(prob, 3)
    })
    return df


# ─── Weather & Production ─────────────────────────────────────────────────────

def generate_weather_data(start_date: date, days: int = 730) -> list[WeatherData]:
    """Generates 2 years of daily weather with realistic tropical monsoon patterns."""
    weather = []
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        month = current_date.month

        if 6 <= month <= 9:
            rainfall = random.uniform(8.0, 45.0) if random.random() < 0.65 else 0.0
            temp = random.uniform(26.0, 34.0)
            humidity = random.uniform(78.0, 96.0)
            condition = "Heavy Rain" if rainfall > 25 else ("Moderate Rain" if rainfall > 5 else "Overcast")
        elif 3 <= month <= 5:
            rainfall = random.uniform(0.0, 10.0) if random.random() < 0.15 else 0.0
            temp = random.uniform(32.0, 43.0)
            humidity = random.uniform(35.0, 60.0)
            condition = "Clear Hot" if rainfall == 0 else "Summer Storm"
        else:
            rainfall = random.uniform(0.0, 3.0) if random.random() < 0.05 else 0.0
            temp = random.uniform(18.0, 29.0)
            humidity = random.uniform(45.0, 70.0)
            condition = "Sunny" if rainfall == 0 else "Light Fog"

        wind = random.uniform(6.0, 24.0)

        weather.append(WeatherData(
            date=current_date,
            rainfall_mm=round(rainfall, 1),
            temperature_c=round(temp, 1),
            humidity_pct=round(humidity, 1),
            wind_speed_kmh=round(wind, 1),
            weather_condition=condition
        ))
    return weather


def generate_production_records(start_date: date, days: int = 730, weather_data: list[WeatherData] = None) -> list[ProductionRecord]:
    """Generates 2 years of daily production data with monsoon seasonality and equipment uptime impacts."""
    if not weather_data:
        weather_data = generate_weather_data(start_date, days)

    records = []
    base_target = 2600.0

    for i in range(days):
        current_date = start_date + timedelta(days=i)
        weather_today = weather_data[i] if i < len(weather_data) else None
        month = current_date.month

        target = base_target * random.uniform(0.96, 1.04)
        weather_impact = 0.0
        seasonality = 1.0

        if 6 <= month <= 9:
            seasonality = random.uniform(0.55, 0.75)
            if weather_today and weather_today.rainfall_mm > 20:
                weather_impact = 0.85
                seasonality *= 0.70
            elif weather_today and weather_today.rainfall_mm > 5:
                weather_impact = 0.50
                seasonality *= 0.85
            else:
                weather_impact = 0.30

        eq_factor = 1.0
        eq_hours = random.uniform(88.0, 115.0)
        if random.random() < 0.12:
            eq_factor = random.uniform(0.78, 0.90)
            eq_hours *= 0.80

        actual = target * seasonality * eq_factor

        records.append(ProductionRecord(
            date=current_date,
            actual_tonnage=round(actual, 1),
            target_tonnage=round(target, 1),
            grade_pct=round(random.uniform(28.5, 42.0), 1),
            equipment_hours=round(eq_hours, 1),
            weather_impact_score=round(weather_impact, 2),
            shift_count=3,
            notes="Monsoon operation" if weather_impact > 0.4 else ("Equipment delay" if eq_factor < 0.9 else None)
        ))
    return records


# ─── Equipment, Alerts, Recommendations ───────────────────────────────────────

def generate_equipment_status() -> list[EquipmentStatus]:
    """Generates fleet data for 12 mining assets."""
    machines = [
        ("CAT 390F Excavator-1", "Excavator", "active", 88.5, 14.2, 76.0, date(2026, 7, 10)),
        ("Komatsu PC800 Excavator-2", "Excavator", "active", 92.0, 15.5, 82.0, date(2026, 7, 25)),
        ("Hitachi EX1200 Excavator-3", "Excavator", "maintenance", 35.0, 3.5, 45.0, date(2026, 8, 20)),
        ("Volvo EC950 Excavator-4", "Excavator", "active", 84.0, 13.0, 68.0, date(2026, 8, 5)),
        ("BelAZ 7555 Dumper-1", "Dumper", "active", 91.0, 16.0, 89.0, date(2026, 7, 18)),
        ("CAT 777G Dumper-2", "Dumper", "active", 87.5, 14.5, 72.0, date(2026, 8, 2)),
        ("Komatsu HD785 Dumper-3", "Dumper", "idle", 15.0, 2.0, 95.0, date(2026, 6, 30)),
        ("Hitachi EH1100 Dumper-4", "Dumper", "active", 80.0, 12.8, 64.0, date(2026, 8, 12)),
        ("Atlas Copco D65 Drill-1", "Drill", "active", 94.0, 17.0, 80.0, date(2026, 8, 1)),
        ("Sandvik DR460i Drill-2", "Drill", "active", 86.0, 13.5, 70.0, date(2026, 7, 28)),
        ("CAT D10T2 Bulldozer-1", "Bulldozer", "active", 82.0, 13.0, 75.0, date(2026, 8, 15)),
        ("Komatsu D375A Bulldozer-2", "Bulldozer", "maintenance", 40.0, 4.0, 50.0, date(2026, 8, 22)),
    ]
    fleet = []
    for m in machines:
        fleet.append(EquipmentStatus(
            name=m[0],
            equipment_type=m[1],
            status=m[2],
            utilization_pct=m[3],
            hours_today=m[4],
            fuel_level_pct=m[5],
            last_maintenance_date=m[6],
        ))
    return fleet


def generate_alerts() -> list[Alert]:
    """Generates active and historical shortfall risk alerts."""
    now = datetime.now()
    alerts = [
        Alert(
            severity="critical",
            title="Heavy Monsoon Inundation at Pit 3",
            description="Continuous rainfall of 34mm recorded. Drainage capacity at Pit 3 exceeded by 40%.",
            root_cause="weather",
            timestamp=now - timedelta(hours=2),
            impact_tons=650.0,
            impact_days=2,
            impact_revenue=78000.0,
            resolved=False,
        ),
        Alert(
            severity="high",
            title="Hitachi EX1200 Hydraulic Pump Failure",
            description="Excavator-3 offline for unscheduled hydraulic seal overhaul. Ore feed from Face B stopped.",
            root_cause="equipment",
            timestamp=now - timedelta(hours=6),
            impact_tons=420.0,
            impact_days=1,
            impact_revenue=50400.0,
            resolved=False,
        ),
        Alert(
            severity="high",
            title="Blasting Window Postponed (Wet Ground)",
            description="Explosive charge loading aborted in Sector 4 due to saturated drill holes.",
            root_cause="blasting",
            timestamp=now - timedelta(hours=14),
            impact_tons=380.0,
            impact_days=1,
            impact_revenue=45600.0,
            resolved=False,
        ),
        Alert(
            severity="medium",
            title="Fuel Delivery Delay for Dumper Fleet",
            description="Access road landslide causing 4-hour delay in diesel tanker arrival.",
            root_cause="supply_chain",
            timestamp=now - timedelta(hours=22),
            impact_tons=180.0,
            impact_days=1,
            impact_revenue=21600.0,
            resolved=False,
        ),
        Alert(
            severity="medium",
            title="Ore Grade Fluctuations at Primary Crusher",
            description="Composite grade dropped from 38% to 29% due to high silt wash-in.",
            root_cause="grade_drop",
            timestamp=now - timedelta(days=1, hours=4),
            impact_tons=220.0,
            impact_days=2,
            impact_revenue=26400.0,
            resolved=False,
        ),
        Alert(
            severity="low",
            title="Scheduled Maintenance for Drill-2",
            description="Routine 500-hour servicing scheduled for tonight shift.",
            root_cause="equipment",
            timestamp=now - timedelta(days=2),
            impact_tons=80.0,
            impact_days=1,
            impact_revenue=9600.0,
            resolved=True,
        ),
    ]
    return alerts


def generate_recommendations() -> list[Recommendation]:
    """Generates initial prioritized recommendations mapped to shortfalls."""
    now = datetime.now()
    return [
        Recommendation(
            title="Deploy Heavy-Duty Dewatering Pumps to Pit 3",
            description="Mobilize 2x 150HP submersible dewatering pumps to lowest bench in Pit 3 to resume haulage.",
            category="weather",
            priority=5,
            impact_estimate="Recovers 500 t/day output; eliminates 2-day pit standing water",
            status="pending",
            created_at=now - timedelta(hours=2),
        ),
        Recommendation(
            title="Redeploy Idle Komatsu HD785 & Reassign CAT 390F",
            description="Activate standby Dumper-3 and redirect CAT 390F to Face C to compensate for Hitachi EX1200 outage.",
            category="equipment",
            priority=5,
            impact_estimate="Recovers 400 t/day; mitigates 90% of excavator downtime loss",
            status="in_progress",
            created_at=now - timedelta(hours=5),
        ),
        Recommendation(
            title="Implement 3-Face Ore Blending Protocol",
            description="Blend ore from Joda High-Grade face (42% Mn) with Jajang stockpile (28% Mn) to stabilize plant feed at 35%.",
            category="blending",
            priority=4,
            impact_estimate="Maintains plant recovery at 82%; avoids 8% beneficiation penalty",
            status="pending",
            created_at=now - timedelta(hours=8),
        ),
        Recommendation(
            title="Reschedule Sector 4 Blasting to Tomorrow Morning Dry Window",
            description="Shift blasting initiation to 09:30 AM after morning surface drainage.",
            category="weather",
            priority=4,
            impact_estimate="Prevents misfire and ensures uniform 15cm rock fragmentation",
            status="pending",
            created_at=now - timedelta(hours=12),
        ),
        Recommendation(
            title="Prioritize Core Drilling in Kasia Extension Sector",
            description="Model 1 identified 93% Mn probability anomaly across 45 MT zone. Fast-track 4 confirmation boreholes.",
            category="exploration",
            priority=3,
            impact_estimate="Unlocks potential 45 MT reserve with high mineral confidence",
            status="pending",
            created_at=now - timedelta(days=1),
        ),
    ]


# ─── Export ───────────────────────────────────────────────────────────────────

def export_all_sample_datasets(output_dir: str = None):
    """
    Exports CSV and GeoJSON sample datasets to disk for hackathon inspection and reproducibility.
    """
    if not output_dir:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.abspath(os.path.join(current_dir, "..", "..", "..", "data", "sample"))

    os.makedirs(output_dir, exist_ok=True)

    # 1. Synthetic Spectral + Geological ML training dataset
    spectral_df = generate_synthetic_spectral_dataset(600)
    spectral_df.to_csv(os.path.join(output_dir, "synthetic_spectral_features.csv"), index=False)

    # 2. Reserve Zones CSV & GeoJSON
    zones = generate_reserve_zones()
    zones_df = pd.DataFrame([{
        "id": i + 1,
        "name": z.name,
        "latitude": z.latitude,
        "longitude": z.longitude,
        "mn_probability": z.mn_probability,
        "estimated_tonnage_mt": z.estimated_tonnage_mt,
        "confidence": z.confidence,
        "geology_type": z.geology_type,
        "area_sq_km": z.area_sq_km,
        "elevation_m": z.elevation_m,
        "rock_type": z.rock_type,
        "discovery_date": z.discovery_date.isoformat(),
    } for i, z in enumerate(zones)])
    zones_df.to_csv(os.path.join(output_dir, "reserves.csv"), index=False)

    geojson_features = []
    for _, row in zones_df.iterrows():
        geojson_features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [row["longitude"], row["latitude"]],
            },
            "properties": {
                "id": int(row["id"]),
                "name": row["name"],
                "mn_probability": float(row["mn_probability"]),
                "estimated_tonnage_mt": float(row["estimated_tonnage_mt"]),
                "confidence": float(row["confidence"]),
                "geology_type": row["geology_type"],
                "area_sq_km": float(row["area_sq_km"]),
                "elevation_m": float(row["elevation_m"]),
                "rock_type": row["rock_type"],
            },
        })
    geojson_obj = {
        "type": "FeatureCollection",
        "features": geojson_features,
    }
    with open(os.path.join(output_dir, "reserves.geojson"), "w") as f:
        json.dump(geojson_obj, f, indent=2)

    # 3. Production History CSV
    start_date = date.today() - timedelta(days=730)
    weather = generate_weather_data(start_date, 730)
    prod = generate_production_records(start_date, 730, weather)

    prod_df = pd.DataFrame([{
        "id": i + 1,
        "date": p.date.isoformat(),
        "actual_tonnage": p.actual_tonnage,
        "target_tonnage": p.target_tonnage,
        "grade_pct": p.grade_pct,
        "equipment_hours": p.equipment_hours,
        "weather_impact_score": p.weather_impact_score,
        "shift_count": p.shift_count,
        "notes": p.notes,
    } for i, p in enumerate(prod)])
    prod_df.to_csv(os.path.join(output_dir, "production_history.csv"), index=False)

    # 4. Weather Data CSV
    weather_df = pd.DataFrame([{
        "id": i + 1,
        "date": w.date.isoformat(),
        "rainfall_mm": w.rainfall_mm,
        "temperature_c": w.temperature_c,
        "humidity_pct": w.humidity_pct,
        "wind_speed_kmh": w.wind_speed_kmh,
        "weather_condition": w.weather_condition,
    } for i, w in enumerate(weather)])
    weather_df.to_csv(os.path.join(output_dir, "weather_data.csv"), index=False)

    # 5. Equipment Fleet CSV
    fleet = generate_equipment_status()
    fleet_df = pd.DataFrame([{
        "id": i + 1,
        "name": e.name,
        "equipment_type": e.equipment_type,
        "status": e.status,
        "utilization_pct": e.utilization_pct,
        "hours_today": e.hours_today,
        "fuel_level_pct": e.fuel_level_pct,
        "last_maintenance_date": e.last_maintenance_date.isoformat(),
    } for i, e in enumerate(fleet)])
    fleet_df.to_csv(os.path.join(output_dir, "equipment_fleet.csv"), index=False)

    print(f"[OK] Exported sample datasets successfully to {output_dir}")


if __name__ == "__main__":
    export_all_sample_datasets()
