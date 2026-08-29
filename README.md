# 🛰️ ManganeseScope — AI-Powered Manganese Reserve Identifier & Mining Optimizer

> **Full-Stack Mining Intelligence Platform** combining satellite spectral proxies, geological datasets, and operational telemetry to identify manganese reserves, forecast daily production output, predict shortfall risks, and recommend real-time corrective actions.

---

## 🎯 Problem Solved

Open-cast manganese mining operations face two chronic bottlenecks:
1. **High Exploration Cost & Low Resolution**: Traditional geological borehole core-sampling is capital-intensive and spatially sparse.
2. **Unplanned Production Shortfalls**: Unanticipated monsoon downpours, equipment hydraulic outages, and blasting delays lead to substantial revenue and throughput losses.

**ManganeseScope** bridges this gap by deploying an ensemble of 4 purpose-built ML models and an interactive dark-themed mining intelligence dashboard.

---

## 🏗️ System Architecture

```text
┌──────────────────────────────────────────────────────────────────────────────────┐
│                             PRESENTATION LAYER                                   │
│                        (React 18 + Vite + Tailwind CSS)                          │
│  ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────┐ │
│  │ 🛰️ Reserve Map   │ │ 📈 Production    │ │ ⚠️ Shortfall     │ │ 💡 Actions & │ │
│  │  (Leaflet+Heat)  │ │   Forecast (TS)  │ │   Risk Radar     │ │    What-If   │ │
│  └──────────────────┘ └──────────────────┘ └──────────────────┘ └──────────────┘ │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │ REST API + WebSocket (/ws)
┌────────────────────────────────────────┴─────────────────────────────────────────┐
│                             FASTAPI BACKEND GATEWAY                              │
│  ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────┐ │
│  │ /predict-reserves│ │/predict-shortfall│ │/recommend-actions│ │/api/production│ │
│  └──────────────────┘ └──────────────────┘ └──────────────────┘ └──────────────┘ │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
┌────────────────────────────────────────┴─────────────────────────────────────────┐
│                              AI / ML ENGINE LAYER                                │
│                                                                                  │
│  ┌─────────────────────────┐            ┌──────────────────────────────────────┐ │
│  │ MODEL 1: Reserve Anomaly│            │ MODEL 2: Production Forecaster       │ │
│  │ (XGBoost / GBDT)        │            │ (Prophet + Seasonality Ensemble)     │ │
│  │ Spectral indices & litho│            │ 7-day forecast with confidence bands │ │
│  └─────────────────────────┘            └──────────────────────────────────────┘ │
│  ┌─────────────────────────┐            ┌──────────────────────────────────────┐ │
│  │ MODEL 3: Shortfall Risk │            │ MODEL 4: Action Recommender          │ │
│  │ (Random Forest)         │            │ (Rules + What-If Optimization)       │ │
│  │ Diagnostics & root cause│            │ Mitigations & tonnage recovery       │ │
│  └─────────────────────────┘            └──────────────────────────────────────┘ │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
┌────────────────────────────────────────┴─────────────────────────────────────────┐
│                     DATA STORAGE & SIMULATION LAYER                              │
│  • SQLite + SQLModel ORM (Spatial & Time Series Store)                           │
│  • Keonjhar-Bonai Mining Belt, Odisha Geological Simulation (20 Reserve Zones)   │
│  • 2 Years Daily Production, Weather & IoT Telemetry CSV Exports                 │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🧠 ML Models & Approach

### 1. Model 1: Manganese Reserve Identifier (`XGBoost` / `GradientBoosting`)
* **Objective**: Predict manganese presence probability, deposit confidence score, and estimated tonnage.
* **Input Features**:
  * `b4_b2_ratio`: Sentinel-2 Red/Blue ratio (Iron Oxide & Mn absorption proxy)
  * `b3_b8_ratio`: Sentinel-2 Green/NIR ratio (Rhodochrosite / Mn carbonate indicator)
  * `ndvi`: Normalized Difference Vegetation Index (measures vegetative chlorosis/stress over mineralized rock)
  * `soil_moisture`: SMAP satellite soil moisture index
  * `lst`: MODIS Land Surface Temperature (°C)
  * `elevation`: Topographic elevation (m AMSL)
  * `rock_type_encoded`: Lithological host formation (Metamorphic/Gondite vs. Sedimentary vs. Igneous)
* **Output**: Manganese probability ($0.0 - 1.0$), confidence score, and 2D spatial probability heatmap.

### 2. Model 2: Production Forecaster (`Prophet` / `Seasonal Time-Series`)
* **Objective**: Forecast daily ore output for 7 to 30 days ahead with $85\%$ confidence intervals.
* **Input Features**: Historical daily tonnage, target quota, weather impact factor, and day-of-week indicators.
* **Monsoon Seasonality**: Incorporates the steep output reduction ($30\% - 50\%$) observed during the Indian monsoon period (June to September).

### 3. Model 3: Production Shortfall Predictor (`Random Forest`)
* **Objective**: Classify shortfall risk (`low`, `medium`, `high`, `critical`) and identify driving root causes.
* **Input Features**: Forecast gap percentage, machine downtime hours, weather severity index, days since last blast, and supply chain index.
* **Output**: Shortfall probability, overall risk rating ($0-100$), estimated tons short, and percentage contribution per root cause (weather vs. equipment vs. blasting vs. supply chain).

### 4. Model 4: Action Recommender & What-If Simulator (Rule Engine + Optimization)
* **Objective**: Generate prioritized operational mitigations tailored to driving shortfall factors.
* **What-If Engine**: Allows mining superintendents to adjust interactive sliders (e.g., *Redeploy $N$ excavators*, *Delay blasting by $X$ days*, *Add extra shift*) and compute predicted tonnage recovery and new risk levels in real time.

---

## 📊 Feature Correlations & Synthetic Data Assumptions

Because live satellite APIs (ESA Copernicus, NASA Earthdata) require authentication keys and high download bandwidth during hackathon evaluation, **ManganeseScope incorporates a deterministic, physics-informed synthetic generator** representing the **Keonjhar-Bonai manganese belt in Odisha, India**:

| Indicator / Feature | Physical Correlation to Manganese | Synthetic Correlation Model |
| :--- | :--- | :--- |
| **Sentinel-2 B4/B2** | Manganese oxides strongly associate with ferric iron alteration. | Elevated in ore zones ($\mu=1.85$) vs. background ($\mu=1.10$). |
| **Sentinel-2 B3/B8** | Rhodochrosite ($MnCO_3$) exhibits distinct absorption near $550\text{nm}$. | Suppressed in ore zones ($\mu=0.68$) vs. background ($\mu=1.15$). |
| **NDVI Index** | High heavy-metal concentration in soil causes phyto-toxicity and vegetative stress. | Lower vegetation index over deposits ($\mu=0.26$) vs. healthy canopy ($\mu=0.58$). |
| **SMAP Soil Moisture** | Exposed rocky ore outcrops exhibit lower moisture retention than clay valleys. | Moderately low moisture ($\mu=0.24$) vs. high soil retention ($\mu=0.38$). |
| **MODIS Surface Temp** | Dark manganese mineral crusts have low thermal albedo and heat faster under solar radiation. | Higher daytime surface temperature ($\mu=36.5^\circ\text{C}$) vs. surroundings ($\mu=29.0^\circ\text{C}$). |
| **Host Rock / Lithology** | Gondite and manganiferous phyllites/schists host major Indian deposits. | Highest base probability assigned to metamorphic gondite formations. |

---

## 🚀 Quick Start Guide

### Prerequisites
* **Python 3.10+**
* **Node.js 18+** and **npm**

### Option A: Local Development (Recommended)

#### 1. Backend Setup
```bash
# Navigate to backend folder
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start FastAPI server (seeds SQLite DB, trains ML models, and exports sample CSVs)
python run.py
```
* Backend will be live at: **`http://localhost:8000`**
* Interactive Swagger Docs: **`http://localhost:8000/docs`**

#### 2. Frontend Setup
```bash
# Open a new terminal in the frontend folder
cd frontend

# Install Node dependencies
npm install

# Start Vite React dev server
npm run dev
```
* Dashboard will be live at: **`http://localhost:5173`**

---

### Option B: Docker Compose
```bash
docker-compose up --build
```
* Frontend: `http://localhost:5173`
* Backend API: `http://localhost:8000/docs`

---

## 🔌 API Endpoints Reference

### 1. Direct Hackathon ML Endpoints

#### `POST /predict-reserves`
Evaluates satellite spectral indicators and returns mineral presence probability:
```json
// Request
{
  "b4_b2_ratio": 1.85,
  "b3_b8_ratio": 0.68,
  "ndvi": 0.26,
  "soil_moisture": 0.24,
  "lst": 36.5,
  "elevation": 580.0,
  "rock_type_encoded": 1
}

// Response
{
  "mn_probability": 0.934,
  "confidence": 0.938,
  "estimated_tonnage_mt": 37.7,
  "classification": "High Potential Anomaly",
  "feature_importance": {
    "b4_b2_ratio": 0.28,
    "ndvi": 0.24,
    "b3_b8_ratio": 0.19,
    ...
  }
}
```

#### `POST /predict-shortfall`
Calculates shortfall probability and identifies driving bottleneck:
```json
// Request
{
  "forecast_gap_pct": 18.0,
  "equipment_downtime_hours": 16.0,
  "weather_severity": 0.75,
  "days_since_blast": 4.0,
  "supply_score": 0.70
}

// Response
{
  "probability": 0.72,
  "overall_risk": 72.0,
  "severity": "high",
  "duration_days": 3,
  "root_cause": "weather",
  "breakdown": {
    "weather": 42,
    "equipment": 28,
    "blasting": 18,
    "supply_chain": 12
  },
  "estimated_tons_short": 680.0
}
```

#### `POST /recommend-actions`
Returns prioritized actionable solutions:
```json
// Request
{
  "root_cause": "weather",
  "severity": "high"
}

// Response
{
  "root_cause": "weather",
  "severity": "high",
  "recommendations": [
    {
      "title": "Deploy High-Volume Dewatering Pumps",
      "description": "Deploy 2x 150HP submersible pumps to lowest pit benches to resume haulage.",
      "category": "weather",
      "priority": 5,
      "impact_estimate": "Recovers 500-700 t/day output; drains standing pit water in 18 hours"
    }
  ]
}
```

### 2. Dashboard REST Endpoints
* `GET /api/reserves` — List all reserve zones with spatial coordinates & tonnages.
* `GET /api/reserves/heatmap` — 2D spatial grid array with manganese probability values.
* `GET /api/production/today` — Current daily output vs. target quota.
* `GET /api/production/history?days=90` — Historical production records.
* `POST /api/production/forecast` — 7-day Prophet forecast.
* `GET /api/production/equipment` — Active fleet status, hours today, and fuel telemetry.
* `GET /api/alerts` — Real-time active alerts feed with impact estimates.
* `GET /api/alerts/risk-score` — Overall mine risk score and root-cause breakdown.
* `GET /api/recommendations` — Active recommended operational mitigations.
* `POST /api/recommendations/whatif` — What-If simulator engine.
* `WS /ws/alerts` — Real-time WebSocket telemetry stream.

---

## 📁 Repository Structure

```text
manganese-scope/
├── docker-compose.yml              # Multi-container orchestration
├── README.md                       # Comprehensive documentation
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application, lifespan & routers
│   │   ├── config.py               # Pydantic environment configuration
│   │   ├── api/                    # Modular API routers
│   │   │   ├── reserves.py         # Reserve queries & heatmap endpoint
│   │   │   ├── production.py       # Production tracking & forecast endpoint
│   │   │   ├── alerts.py           # Alerts & risk score endpoint
│   │   │   └── recommendations.py  # Recommendations & what-if endpoint
│   │   ├── ml/                     # Machine Learning engine layer
│   │   │   ├── reserve_identifier.py   # Model 1: XGBoost/GBDT
│   │   │   ├── production_forecaster.py# Model 2: Prophet/Seasonality
│   │   │   ├── shortfall_predictor.py  # Model 3: Random Forest
│   │   │   └── recommendation_engine.py# Model 4: Action Engine
│   │   ├── data/
│   │   │   └── sample_data_generator.py# Synthetic dataset & CSV generator
│   │   ├── db/
│   │   │   ├── models.py           # SQLModel table schemas
│   │   │   ├── connection.py       # Database connection & session
│   │   │   └── seed.py             # Database seeder
│   │   └── schemas/
│   │       └── schemas.py          # Pydantic request & response contracts
│   ├── models/                     # Serialized .joblib model artifacts
│   ├── requirements.txt            # Python dependencies
│   ├── run.py                      # App entrypoint
│   └── Dockerfile                  # Backend container specification
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── MapView.jsx         # Leaflet Satellite Map & Anomaly Heatmap
│   │   │   ├── Production.jsx      # Gauge, 7-Day Forecast & Seasonality
│   │   │   ├── Alerts.jsx          # Risk Gauge, Breakdown & Alert Feed
│   │   │   └── Recommendations.jsx # Action Cards & What-If Simulator
│   │   ├── components/             # Reusable UI component library
│   │   │   ├── SatelliteMap.jsx
│   │   │   ├── ForecastChart.jsx
│   │   │   ├── ProductionGauge.jsx
│   │   │   ├── RiskGauge.jsx
│   │   │   ├── AlertFeed.jsx
│   │   │   ├── ActionCard.jsx
│   │   │   ├── EquipmentChart.jsx
│   │   │   ├── StatsCard.jsx
│   │   │   ├── WhatIfSimulator.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   └── Layout.jsx
│   │   ├── api/
│   │   │   └── client.js           # Axios API client & WebSocket connector
│   │   ├── App.jsx                 # Client router
│   │   ├── main.jsx                # React DOM entry
│   │   └── index.css               # Tailwind CSS styles & themes
│   ├── package.json                # Frontend dependencies
│   ├── vite.config.js              # Vite configuration
│   └── Dockerfile                  # Frontend container specification
└── data/
    └── sample/                     # Exported CSV and GeoJSON sample datasets
        ├── reserves.csv
        ├── reserves.geojson
        ├── synthetic_spectral_features.csv
        ├── production_history.csv
        ├── weather_data.csv
        └── equipment_fleet.csv
```

---

## 🏆 Hackathon Highlights & USPs

1. **End-to-End Operational Pipeline**: From satellite spectral simulation to ML inference to interactive decision-making.
2. **Specialized Multi-Model Design**: Rather than a single generic model, four focused models solve distinct operational hurdles.
3. **Geospatial & Spatial Heatmap Visualization**: Live Leaflet satellite map with dynamic manganese probability heatmaps.
4. **Interactive What-If Simulation**: Actionable decision support enabling instant scenario analysis for mine managers.
5. **Robust Fallbacks & Zero External API Key Friction**: Can run seamlessly in offline evaluation environments.
