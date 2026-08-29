import os
import joblib
import numpy as np
import pandas as pd
from datetime import date, timedelta
from app.config import settings

# Graceful import of Prophet with statistical/regression fallback
try:
    from prophet import Prophet
    HAS_PROPHET = True
except Exception:
    HAS_PROPHET = False

class ProductionForecaster:
    """
    Model 2: Production Forecaster
    Generates 7-day to 30-day production output forecasts incorporating:
    - Base production baseline
    - Day-of-week & monthly seasonality (notably Indian Monsoon dip)
    - Weather regressors (rainfall severity)
    - Confidence uncertainty intervals (lower / upper bounds)
    """
    def __init__(self):
        self.model_path = os.path.join(settings.MODEL_DIR, "production_forecaster.joblib")
        self.model = None
        self.history_df = None
        self.base_mean = 2600.0
        self.base_std = 250.0

    def train(self, production_records):
        records_data = [
            {
                "ds": p.date,
                "y": p.actual_tonnage,
                "target": p.target_tonnage,
                "weather_impact": p.weather_impact_score
            } for p in production_records
        ]
        if not records_data:
            return self
            
        df = pd.DataFrame(records_data)
        df['ds'] = pd.to_datetime(df['ds']).dt.tz_localize(None)
        self.history_df = df
        self.base_mean = float(df['y'].mean())
        self.base_std = float(df['y'].std())

        if HAS_PROPHET:
            try:
                self.model = Prophet(
                    yearly_seasonality=True,
                    weekly_seasonality=True,
                    daily_seasonality=False,
                    interval_width=0.85
                )
                self.model.add_regressor('weather_impact')
                self.model.fit(df)
                os.makedirs(settings.MODEL_DIR, exist_ok=True)
                joblib.dump({"model": self.model, "type": "prophet"}, self.model_path)
                return self
            except Exception as e:
                print(f"Prophet fitting fallback: {e}")

        # Statistical fallback model
        stats_model = {
            "mean": self.base_mean,
            "std": self.base_std,
            "recent_trend": float(df['y'].tail(14).mean()),
            "type": "statistical"
        }
        self.model = stats_model
        os.makedirs(settings.MODEL_DIR, exist_ok=True)
        joblib.dump(stats_model, self.model_path)
        return self

    def load(self):
        if os.path.exists(self.model_path):
            loaded = joblib.load(self.model_path)
            if isinstance(loaded, dict) and loaded.get("type") == "prophet":
                self.model = loaded["model"]
            else:
                self.model = loaded

    def forecast(self, days: int = 7, future_weather_impact: list[float] = None) -> list[dict]:
        if not self.model:
            self.load()

        today = date.today()
        forecast_list = []

        if HAS_PROPHET and hasattr(self.model, 'predict'):
            try:
                future = self.model.make_future_dataframe(periods=days)
                mean_impact = 0.25
                if future_weather_impact and len(future_weather_impact) >= days:
                    impacts = [mean_impact] * (len(future) - days) + future_weather_impact[:days]
                else:
                    impacts = [mean_impact] * len(future)
                future['weather_impact'] = impacts
                
                pred_df = self.model.predict(future)
                res = pred_df.tail(days)
                for i, (_, row) in enumerate(res.iterrows()):
                    f_date = today + timedelta(days=i + 1)
                    pred = max(200.0, float(row['yhat']))
                    lower = max(100.0, float(row['yhat_lower']))
                    upper = float(row['yhat_upper'])
                    forecast_list.append({
                        "date": f_date,
                        "predicted": round(pred, 1),
                        "lower": round(lower, 1),
                        "upper": round(upper, 1),
                        "target": 2600.0
                    })
                return forecast_list
            except Exception as e:
                print(f"Prophet prediction error, using fallback: {e}")

        # Statistical fallback forecast with seasonal & weather adjustments
        current_month = today.month
        monsoon_factor = 0.65 if 6 <= current_month <= 9 else 1.0
        
        for i in range(days):
            f_date = today + timedelta(days=i + 1)
            weather_imp = future_weather_impact[i] if (future_weather_impact and i < len(future_weather_impact)) else 0.20
            
            # Weekend / maintenance slight variation
            dow = f_date.weekday()
            dow_factor = 0.90 if dow == 6 else 1.0
            
            w_penalty = 1.0 - (weather_imp * 0.35)
            pred = self.base_mean * monsoon_factor * dow_factor * w_penalty * np.random.uniform(0.96, 1.04)
            lower = pred * 0.88
            upper = pred * 1.12
            
            forecast_list.append({
                "date": f_date,
                "predicted": round(float(pred), 1),
                "lower": round(float(lower), 1),
                "upper": round(float(upper), 1),
                "target": 2600.0
            })
            
        return forecast_list
