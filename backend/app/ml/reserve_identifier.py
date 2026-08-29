import os
import joblib
import numpy as np
import pandas as pd
from app.config import settings

# Attempt XGBoost import with graceful fallback to RandomForestClassifier
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

class ReserveIdentifier:
    """
    Model 1: Manganese Reserve Identifier
    Predicts the presence and probability of manganese ore based on:
    - B4/B2 (Fe/Mn absorption proxy)
    - B3/B8 (Rhodochrosite index)
    - NDVI (Vegetation stress indicator)
    - Soil Moisture (SMAP)
    - Land Surface Temp (LST)
    - Elevation & Rock Type Encoding
    """
    def __init__(self):
        self.model_path = os.path.join(settings.MODEL_DIR, "reserve_identifier.joblib")
        self.feature_names = ['b4_b2_ratio', 'b3_b8_ratio', 'ndvi', 'soil_moisture', 'lst', 'elevation', 'rock_type_encoded']
        self.model = None

    def generate_training_data(self, zones=None):
        np.random.seed(42)
        n_samples = 600
        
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
        
        X = np.column_stack([b4_b2, b3_b8, ndvi, soil_moisture, lst, elevation, rock_type_encoded])
        y = is_reserve
        return X, y

    def train(self, zones=None):
        X, y = self.generate_training_data(zones)
        if HAS_XGBOOST:
            self.model = xgb.XGBClassifier(
                n_estimators=120,
                max_depth=5,
                learning_rate=0.08,
                random_state=42,
                eval_metric='logloss'
            )
        else:
            self.model = GradientBoostingClassifier(
                n_estimators=120,
                max_depth=5,
                learning_rate=0.08,
                random_state=42
            )
            
        self.model.fit(X, y)
        os.makedirs(settings.MODEL_DIR, exist_ok=True)
        joblib.dump(self.model, self.model_path)
        return self

    def load(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            self.train()

    def predict(self, features: list[float]) -> float:
        if not self.model:
            self.load()
        if not self.model:
            return 0.5
        
        feat_array = np.array([features])
        prob = float(self.model.predict_proba(feat_array)[0][1])
        return round(prob, 4)

    def predict_detailed(self, features_dict: dict) -> dict:
        """
        Detailed prediction returning probability, confidence score, estimated tonnage proxy, and anomaly classification.
        """
        feats = [
            float(features_dict.get('b4_b2_ratio', 1.5)),
            float(features_dict.get('b3_b8_ratio', 0.8)),
            float(features_dict.get('ndvi', 0.3)),
            float(features_dict.get('soil_moisture', 0.25)),
            float(features_dict.get('lst', 35.0)),
            float(features_dict.get('elevation', 550.0)),
            float(features_dict.get('rock_type_encoded', 1))
        ]
        prob = self.predict(feats)
        confidence = round(0.70 + abs(prob - 0.5) * 0.55, 3)
        est_tonnage = round(prob * 35.0 + 5.0, 1) if prob > 0.4 else 0.0
        
        status = "High Potential Anomaly" if prob > 0.75 else ("Moderate Indicator" if prob > 0.50 else "Barren / Low Indicator")
        return {
            "mn_probability": prob,
            "confidence": confidence,
            "estimated_tonnage_mt": est_tonnage,
            "classification": status,
            "features_analyzed": features_dict,
            "feature_importance": self.get_feature_importance()
        }

    def get_feature_importance(self) -> dict[str, float]:
        if not self.model:
            self.load()
        if not self.model:
            return {}
            
        importances = self.model.feature_importances_
        return {f: round(float(imp), 4) for f, imp in zip(self.feature_names, importances)}

    def generate_heatmap_grid(self, lat_range: tuple = (21.4, 21.8), lon_range: tuple = (85.4, 85.8), resolution: int = 24) -> list[dict]:
        grid = []
        lat_step = (lat_range[1] - lat_range[0]) / resolution
        lon_step = (lon_range[1] - lon_range[0]) / resolution
        
        # Center of highest known mineralization (Joda/Barbil sector around 21.62, 85.44)
        center_lat, center_lon = 21.62, 85.44
        
        for i in range(resolution):
            for j in range(resolution):
                lat = lat_range[0] + i * lat_step
                lon = lon_range[0] + j * lon_step
                
                # Spatial distance decay with structural fault line along NE-SW axis
                dist_center = np.sqrt((lat - center_lat)**2 + (lon - center_lon)**2)
                fault_line_factor = np.exp(-abs((lat - 21.4) - 0.9 * (lon - 85.4)) * 8)
                
                b4_b2 = 1.2 + 0.9 * fault_line_factor + np.sin(lat * 30) * 0.15
                b3_b8 = 1.1 - 0.4 * fault_line_factor
                ndvi = 0.55 - 0.25 * fault_line_factor
                moisture = 0.35 - 0.10 * fault_line_factor
                lst = 30.0 + 8.0 * fault_line_factor
                elevation = 500.0 + 150.0 * np.cos(lon * 20)
                rock_type = 1 if fault_line_factor > 0.4 else 0
                
                prob = self.predict([b4_b2, b3_b8, ndvi, moisture, lst, elevation, rock_type])
                grid.append({
                    "latitude": round(lat, 5),
                    "longitude": round(lon, 5),
                    "probability": round(prob, 4)
                })
                
        return grid
