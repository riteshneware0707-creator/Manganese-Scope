import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from app.config import settings

class ShortfallPredictor:
    """
    Model 3: Shortfall Predictor
    Predicts the risk, probability, and primary root cause of production shortfalls using:
    - Forecast gap percentage (target vs forecast)
    - Total equipment downtime hours
    - Weather severity score (rainfall / storm index)
    - Days elapsed since last successful blast
    - Supply chain availability index (fuel/parts)
    """
    def __init__(self):
        self.model_path = os.path.join(settings.MODEL_DIR, "shortfall_predictor.joblib")
        self.feature_names = ["forecast_gap_pct", "equipment_downtime", "weather_severity", "days_since_blast", "supply_score"]
        self.model = None

    def generate_training_data(self, records=None, equipment=None, alerts=None):
        np.random.seed(42)
        n_samples = 400
        
        forecast_gap_pct = np.random.uniform(-10.0, 35.0, n_samples)
        equipment_downtime = np.random.exponential(12.0, n_samples)
        weather_severity = np.random.beta(2, 5, n_samples) # Most days low-mid, some high
        days_since_blast = np.random.uniform(0.0, 12.0, n_samples)
        supply_score = np.random.beta(5, 2, n_samples) # Most days high supply, some low
        
        # Ground truth shortfall label
        risk_metric = (
            0.35 * (forecast_gap_pct / 30.0) +
            0.30 * (equipment_downtime / 36.0) +
            0.25 * weather_severity +
            0.15 * (days_since_blast / 10.0) +
            0.20 * (1.0 - supply_score)
        )
        is_shortfall = (risk_metric > 0.48).astype(int)
        
        X = np.column_stack([forecast_gap_pct, equipment_downtime, weather_severity, days_since_blast, supply_score])
        y = is_shortfall
        return X, y

    def train(self, records=None, equipment=None, alerts=None):
        X, y = self.generate_training_data(records, equipment, alerts)
        self.model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
        self.model.fit(X, y)
        os.makedirs(settings.MODEL_DIR, exist_ok=True)
        joblib.dump(self.model, self.model_path)
        return self

    def load(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            self.train()

    def predict(self, features: list[float]) -> dict:
        if not self.model:
            self.load()
        if not self.model:
            return {
                "probability": 0.35,
                "overall_risk": 35.0,
                "severity": "medium",
                "duration_days": 1,
                "root_cause": "weather",
                "root_cause_scores": {"weather": 0.4, "equipment": 0.3, "blasting": 0.2, "supply_chain": 0.1},
                "breakdown": {"weather": 40, "equipment": 30, "blasting": 20, "supply_chain": 10}
            }
            
        prob = float(self.model.predict_proba([features])[0][1])
        
        # Severity mapping
        if prob >= 0.75:
            severity = "critical"
        elif prob >= 0.50:
            severity = "high"
        elif prob >= 0.25:
            severity = "medium"
        else:
            severity = "low"
            
        f_gap, eq_down, w_sev, d_blast, sup_score = features
        
        # Compute normalized root cause contribution scores
        scores = {
            "equipment": round(min(1.0, float(eq_down) / 36.0), 3),
            "weather": round(min(1.0, float(w_sev)), 3),
            "blasting": round(min(1.0, float(d_blast) / 8.0), 3),
            "supply_chain": round(min(1.0, max(0.0, 1.0 - float(sup_score))), 3)
        }
        
        root_cause = max(scores, key=scores.get)
        total_score = sum(scores.values()) or 1.0
        breakdown = {k: int(round((v / total_score) * 100)) for k, v in scores.items()}
        
        overall_risk_score = round(prob * 100.0, 1)
        est_tons_short = round(max(0.0, f_gap * 26.0 + eq_down * 18.0 + w_sev * 300.0), 1)

        return {
            "probability": round(prob, 3),
            "overall_risk": overall_risk_score,
            "severity": severity,
            "duration_days": max(1, int(round(prob * 4 + w_sev * 2))),
            "root_cause": root_cause,
            "root_cause_scores": scores,
            "breakdown": breakdown,
            "estimated_tons_short": est_tons_short
        }
        
    def get_risk_score(self, current_features: list[float] = None) -> dict:
        if not current_features:
            # Default active mine operating state
            current_features = [16.5, 14.0, 0.65, 3.5, 0.75]
        return self.predict(current_features)
