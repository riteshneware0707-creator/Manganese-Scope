import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app

def test_full_pipeline_end_to_end():
    with TestClient(app) as client:
        # 1. Root check
        res = client.get("/")
        assert res.status_code == 200
        assert res.json()["status"] == "operational"
        print("[TEST] Root healthcheck passed.")

        # 2. Reserves endpoints
        res = client.get("/api/reserves/")
        assert res.status_code == 200
        zones = res.json()["zones"]
        assert len(zones) >= 15
        assert res.json()["total_estimated_tonnage"] > 100.0
        print(f"[TEST] Reserves API passed ({len(zones)} zones loaded).")

        # 3. Heatmap endpoint
        res = client.get("/api/reserves/heatmap")
        assert res.status_code == 200
        grid = res.json()["grid"]
        assert len(grid) > 50
        print(f"[TEST] Heatmap API passed ({len(grid)} grid points generated).")

        # 4. Production Today & History
        res = client.get("/api/production/today")
        assert res.status_code == 200
        assert "actual_tonnage" in res.json()

        res = client.get("/api/production/history?days=30")
        assert res.status_code == 200
        assert len(res.json()["records"]) == 30
        print("[TEST] Production history & today passed.")

        # 5. Production Forecast (Model 2)
        res = client.post("/api/production/forecast")
        assert res.status_code == 200
        forecast = res.json()["forecast"]
        assert len(forecast) == 7
        assert forecast[0]["predicted"] > 500.0
        print(f"[TEST] Model 2 Forecaster passed (7-day forecast generated).")

        # 6. Equipment fleet
        res = client.get("/api/production/equipment")
        assert res.status_code == 200
        assert len(res.json()) == 12
        print("[TEST] Equipment fleet passed (12 machines).")

        # 7. Alerts & Risk Score (Model 3)
        res = client.get("/api/alerts/")
        assert res.status_code == 200
        assert len(res.json()["alerts"]) > 0

        res = client.get("/api/alerts/risk-score")
        assert res.status_code == 200
        risk = res.json()
        assert "overall_risk" in risk
        assert "breakdown" in risk
        print(f"[TEST] Model 3 Shortfall Predictor passed (Risk: {risk['overall_risk']}/100, Root Cause: {risk['root_cause']}).")

        # 8. Recommendations & What-If (Model 4)
        res = client.get("/api/recommendations/")
        assert res.status_code == 200
        recs = res.json()["recommendations"]
        assert len(recs) > 0

        whatif_payload = {
            "scenario_type": "operational_mitigation",
            "action": "redeploy_equipment",
            "excavators": 2,
            "delay_blasting_days": 1,
            "extra_shift": True,
            "current_gap_tons": 1500.0
        }
        res = client.post("/api/recommendations/whatif", json=whatif_payload)
        assert res.status_code == 200
        whatif_res = res.json()
        assert whatif_res["improvement_pct"] > 0
        assert whatif_res["predicted_recovery_tons"] > 500.0
        print(f"[TEST] Model 4 Action & What-If passed (Recovery: {whatif_res['predicted_recovery_tons']} t, Improvement: {whatif_res['improvement_pct']}%).")

        # 9. Direct Hackathon ML Endpoints
        # A. /predict-reserves
        res_req = {
            "b4_b2_ratio": 1.95,
            "b3_b8_ratio": 0.65,
            "ndvi": 0.22,
            "soil_moisture": 0.23,
            "lst": 37.0,
            "elevation": 590.0,
            "rock_type_encoded": 1
        }
        res = client.post("/predict-reserves", json=res_req)
        assert res.status_code == 200
        res_pred = res.json()
        assert res_pred["mn_probability"] > 0.5
        assert "feature_importance" in res_pred
        print(f"[TEST] Direct /predict-reserves passed (Probability: {res_pred['mn_probability']}, Class: {res_pred['classification']}).")

        # B. /predict-shortfall
        sf_req = {
            "forecast_gap_pct": 20.0,
            "equipment_downtime_hours": 18.0,
            "weather_severity": 0.80,
            "days_since_blast": 5.0,
            "supply_score": 0.65
        }
        res = client.post("/predict-shortfall", json=sf_req)
        assert res.status_code == 200
        sf_pred = res.json()
        assert sf_pred["overall_risk"] > 50.0
        print(f"[TEST] Direct /predict-shortfall passed (Risk: {sf_pred['overall_risk']}, Severity: {sf_pred['severity']}).")

        # C. /recommend-actions
        rec_req = {
            "root_cause": "weather",
            "severity": "high",
            "current_shortfall_tons": 800.0
        }
        res = client.post("/recommend-actions", json=rec_req)
        assert res.status_code == 200
        rec_pred = res.json()
        assert len(rec_pred["recommendations"]) > 0
        print(f"[TEST] Direct /recommend-actions passed ({len(rec_pred['recommendations'])} actions returned).")

    print("\n[ALL TESTS PASSED SUCCESSFULLY!]")

if __name__ == "__main__":
    test_full_pipeline_end_to_end()
