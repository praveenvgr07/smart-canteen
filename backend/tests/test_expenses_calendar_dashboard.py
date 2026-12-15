from datetime import date

from tests.conftest import auth_headers_for, valid_prediction_payload


def test_expenses_crud_and_summary(client, seed_users):
    manager_headers = auth_headers_for(seed_users["manager"])
    staff_headers = auth_headers_for(seed_users["staff"])
    today_str = date.today().isoformat()

    # Staff cannot manage expenses
    assert client.get("/api/v1/expenses/", headers=staff_headers).status_code == 403

    e1 = client.post(
        "/api/v1/expenses/",
        json={
            "expense_name": "Gas Cylinder",
            "expense_category": "Utilities",
            "amount": 1200.50,
            "expense_date": today_str,
            "description": "Kitchen LPG",
        },
        headers=manager_headers,
    )
    assert e1.status_code == 201

    e2 = client.post(
        "/api/v1/expenses/",
        json={
            "expense_name": "Cleaning Supplies",
            "expense_category": "Maintenance",
            "amount": 350.00,
            "expense_date": today_str,
        },
        headers=manager_headers,
    )
    assert e2.status_code == 201

    # Filter by category
    filtered = client.get("/api/v1/expenses/?category=Utilities", headers=manager_headers)
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1

    # Summary check
    summary = client.get(f"/api/v1/expenses/summary?target_date={today_str}", headers=manager_headers)
    assert summary.status_code == 200
    assert summary.json()["daily_expenses"] == 1550.50
    assert summary.json()["monthly_expenses"] == 1550.50


def test_calendar_crud(client, seed_users):
    manager_headers = auth_headers_for(seed_users["manager"])
    cust_headers = auth_headers_for(seed_users["customer"])

    cal_payload = {
        "calendar_date": "2026-12-20",
        "day_type": "Event Day",
        "is_working_day": True,
        "is_holiday": False,
        "event_type": "Cultural Fest",
        "event_name": "Winter Fest",
        "is_cultural_event": True,
    }
    assert client.post("/api/v1/calendar/", json=cal_payload, headers=cust_headers).status_code == 403
    created = client.post("/api/v1/calendar/", json=cal_payload, headers=manager_headers)
    assert created.status_code == 201

    fetched = client.get("/api/v1/calendar/2026-12-20", headers=cust_headers)
    assert fetched.status_code == 200
    assert fetched.json()["event_name"] == "Winter Fest"


def test_dashboard_calculations_from_real_db_records(client, seed_users, seed_catalog):
    manager_headers = auth_headers_for(seed_users["manager"])
    cust_headers = auth_headers_for(seed_users["customer"])
    today_str = date.today().isoformat()

    # Customer cannot access dashboard reports
    assert client.get("/api/v1/dashboard/summary", headers=cust_headers).status_code == 403

    # Create an order (2 x F001 @ 30 = 60, 1 x F002 @ 50 = 50 => 110)
    ord_resp = client.post(
        "/api/v1/orders/",
        json={
            "items": [
                {"food_id": "F001", "quantity": 2},
                {"food_id": "F002", "quantity": 1},
            ]
        },
        headers=cust_headers,
    )
    assert ord_resp.status_code == 201

    # Record wastage on Rice (ing_id = seed_catalog["ingredients"][0].ingredient_id, unit cost 55 * 2 = 110)
    rice_id = seed_catalog["ingredients"][0].ingredient_id
    client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "transaction_type": "WASTAGE",
            "quantity": 2.0,
            "unit_cost": 55.0,
        },
        headers=manager_headers,
    )

    # Record expense
    client.post(
        "/api/v1/expenses/",
        json={
            "expense_name": "Electricity",
            "expense_category": "Utilities",
            "amount": 500.0,
            "expense_date": today_str,
        },
        headers=manager_headers,
    )

    # Record prediction + actual demand for today
    pred = client.post(
        "/api/v1/predictions/",
        json=valid_prediction_payload("F001", today_str),
        headers=manager_headers,
    ).json()
    client.post(
        "/api/v1/actual-demand/",
        json={
            "food_id": "F001",
            "demand_date": today_str,
            "meal_slot": "breakfast",
            "actual_quantity": 120,
        },
        headers=manager_headers,
    )

    dash = client.get(f"/api/v1/dashboard/summary?target_date={today_str}", headers=manager_headers)
    assert dash.status_code == 200
    s = dash.json()
    assert s["total_food_items"] == 4
    assert s["available_food_items"] == 3
    assert s["total_orders"] == 1
    assert s["total_sales"] == 110.0
    assert s["daily_revenue"] == 110.0
    assert s["monthly_revenue"] == 110.0
    assert s["low_stock_count"] == 1
    assert s["total_wastage_quantity"] == 2.0
    assert s["total_wastage_cost"] == 110.0
    assert s["daily_expenses"] == 500.0
    assert s["total_predicted_demand_today"] == pred["predicted_demand"]
    assert s["total_actual_demand_today"] == 120
    assert s["popular_food_items"][0]["food_id"] == "F001"
