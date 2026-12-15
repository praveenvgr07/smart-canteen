import math
from pathlib import Path

import pandas as pd

from app.services.model_loader import get_demand_model
from tests.conftest import auth_headers_for, valid_prediction_payload


def test_model_loading_and_schema_extraction():
    bundle = get_demand_model()
    assert len(bundle.feature_names) == 29
    assert len(bundle.numeric_features) == 21
    assert len(bundle.categorical_features) == 8
    assert "is_working_day" not in bundle.feature_names
    assert "is_holiday" not in bundle.feature_names
    assert "day_type" not in bundle.feature_names
    assert "holiday_name" not in bundle.feature_names
    assert "temperature" not in bundle.feature_names
    assert "humidity" not in bundle.feature_names
    assert "rainfall" not in bundle.feature_names
    assert "stockout_flag" not in bundle.feature_names


def test_single_and_batch_prediction_and_persistence(client, seed_users, seed_catalog):
    staff_headers = auth_headers_for(seed_users["staff"])
    cust_headers = auth_headers_for(seed_users["customer"])

    payload = valid_prediction_payload("F001", "2026-12-14")

    # Customer cannot invoke predictions
    assert client.post("/api/v1/predictions/", json=payload, headers=cust_headers).status_code == 403

    # Single prediction
    resp = client.post("/api/v1/predictions/", json=payload, headers=staff_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["predicted_demand"], int)
    assert body["predicted_demand"] >= 0
    assert body["recommended_preparation"] >= body["predicted_demand"]
    assert body["recommended_preparation"] == math.ceil(body["predicted_demand"] * 1.05)

    # Batch prediction (2 items)
    p2 = valid_prediction_payload("F002", "2026-12-14")
    p2["selling_price"] = 50.0
    p2["preparation_cost"] = 25.0
    batch_resp = client.post(
        "/api/v1/predictions/batch",
        json={"items": [payload, p2]},
        headers=staff_headers,
    )
    assert batch_resp.status_code == 200
    assert batch_resp.json()["total"] == 2

    # Historical predictions retrieved
    hist = client.get("/api/v1/predictions/?forecast_date=2026-12-14", headers=staff_headers)
    assert hist.status_code == 200
    assert hist.json()["total"] == 2


def test_prediction_preprocessing_consistency_against_dataset_row(client, seed_users, seed_catalog):
    """Verify API preprocessing produces the exact same prediction as direct pipeline inference."""
    staff_headers = auth_headers_for(seed_users["staff"])
    csv_path = Path(__file__).resolve().parents[2] / "smart_canteen_dataset.csv"
    df = pd.read_csv(csv_path, nrows=10)
    # Pick a row whose food_id exists in seed_catalog (e.g. F001 or F002 or F051)
    row = df[df["food_id"].isin(["F001", "F002", "F051"])].iloc[0]

    bundle = get_demand_model()
    X_direct = pd.DataFrame([row[list(bundle.feature_names)].to_dict()])
    X_direct["day"] = X_direct["day"].astype(str)
    direct_pred = max(0, round(float(bundle.pipeline.predict(X_direct)[0])))

    api_payload = {
        "date": str(row["date"]),
        "day": int(row["day"]),
        "day_of_week": str(row["day_of_week"]),
        "semester": str(row["semester"]),
        "food_id": str(row["food_id"]),
        "food_category": str(row["food_category"]),
        "cuisine": str(row["cuisine"]),
        "meal_slot": str(row["meal_slot"]),
        "event_type": None if pd.isna(row["event_type"]) else str(row["event_type"]),
        "week_number": int(row["week_number"]),
        "month": int(row["month"]),
        "year": int(row["year"]),
        "is_weekend": int(row["is_weekend"]),
        "is_cultural_event": int(row["is_cultural_event"]),
        "is_technical_event": int(row["is_technical_event"]),
        "is_sports_event": int(row["is_sports_event"]),
        "is_exam_day": int(row["is_exam_day"]),
        "is_placement_day": int(row["is_placement_day"]),
        "selling_price": float(row["selling_price"]),
        "preparation_cost": float(row["preparation_cost"]),
        "preparation_time_minutes": int(row["preparation_time_minutes"]),
        "shelf_life_hours": float(row["shelf_life_hours"]),
        "food_popularity_score": float(row["food_popularity_score"]),
        "discount_percentage": float(row["discount_percentage"]),
        "ingredient_count": int(row["ingredient_count"]),
        "previous_day_demand": float(row["previous_day_demand"]),
        "previous_7_day_average_demand": float(row["previous_7_day_average_demand"]),
        "previous_30_day_average_demand": float(row["previous_30_day_average_demand"]),
        "previous_week_demand": float(row["previous_week_demand"]),
        "previous_month_demand": float(row["previous_month_demand"]),
    }

    resp = client.post("/api/v1/predictions/", json=api_payload, headers=staff_headers)
    assert resp.status_code == 200
    assert resp.json()["predicted_demand"] == direct_pred


def test_prediction_missing_and_unexpected_feature_detection(client, seed_users, seed_catalog):
    staff_headers = auth_headers_for(seed_users["staff"])

    # Missing required feature
    missing_payload = valid_prediction_payload("F001", "2026-12-14")
    del missing_payload["previous_day_demand"]
    r_missing = client.post("/api/v1/predictions/", json=missing_payload, headers=staff_headers)
    assert r_missing.status_code == 422

    # Unexpected feature (weather / stockout_flag)
    extra_payload = valid_prediction_payload("F001", "2026-12-14")
    extra_payload["temperature"] = 30.0
    r_extra = client.post("/api/v1/predictions/", json=extra_payload, headers=staff_headers)
    assert r_extra.status_code == 422

    # Unavailable food rejected
    unavail = valid_prediction_payload("F099", "2026-12-14")
    unavail["meal_slot"] = "snacks"
    r_unavail = client.post("/api/v1/predictions/", json=unavail, headers=staff_headers)
    assert r_unavail.status_code == 400


def test_actual_demand_and_mae_rmse_comparison(client, seed_users, seed_catalog):
    staff_headers = auth_headers_for(seed_users["staff"])

    p1 = valid_prediction_payload("F001", "2026-12-14")
    p2 = valid_prediction_payload("F002", "2026-12-14")
    p2["selling_price"] = 50.0
    p2["preparation_cost"] = 25.0

    r1 = client.post("/api/v1/predictions/", json=p1, headers=staff_headers).json()
    r2 = client.post("/api/v1/predictions/", json=p2, headers=staff_headers).json()

    # Record actual demands
    a1_qty = r1["predicted_demand"] + 10
    a2_qty = max(0, r2["predicted_demand"] - 20)

    resp1 = client.post(
        "/api/v1/actual-demand/",
        json={
            "food_id": "F001",
            "demand_date": "2026-12-14",
            "meal_slot": "breakfast",
            "actual_quantity": a1_qty,
        },
        headers=staff_headers,
    )
    assert resp1.status_code == 201

    resp2 = client.post(
        "/api/v1/actual-demand/",
        json={
            "food_id": "F002",
            "demand_date": "2026-12-14",
            "meal_slot": "breakfast",
            "actual_quantity": a2_qty,
        },
        headers=staff_headers,
    )
    assert resp2.status_code == 201

    comp = client.get("/api/v1/actual-demand/comparison", headers=staff_headers)
    assert comp.status_code == 200
    report = comp.json()
    assert report["total_compared_records"] == 2
    expected_err1 = abs(a1_qty - r1["predicted_demand"])
    expected_err2 = abs(a2_qty - r2["predicted_demand"])
    expected_mae = round((expected_err1 + expected_err2) / 2, 4)
    expected_rmse = round(math.sqrt((expected_err1**2 + expected_err2**2) / 2), 4)
    assert report["mae"] == expected_mae
    assert report["rmse"] == expected_rmse
