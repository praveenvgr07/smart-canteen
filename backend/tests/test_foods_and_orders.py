from datetime import date

from app.models.order import Order
from tests.conftest import auth_headers_for


def test_food_crud_search_filter_and_soft_delete(client, seed_users, seed_catalog):
    manager_headers = auth_headers_for(seed_users["manager"])
    cust_headers = auth_headers_for(seed_users["customer"])

    # Public search & filter
    res = client.get("/api/v1/foods/?category=Breakfast&cuisine=South%20Indian")
    assert res.status_code == 200
    assert res.json()["total"] == 2

    res_search = client.get("/api/v1/foods/?search=Masala")
    assert res_search.status_code == 200
    assert len(res_search.json()["items"]) == 1
    assert res_search.json()["items"][0]["food_id"] == "F002"

    # Customer cannot create food
    new_food = {
        "food_id": "F010",
        "food_name": "Poha",
        "food_category": "Breakfast",
        "cuisine": "North Indian",
        "meal_slot": "breakfast",
        "selling_price": 25.0,
        "preparation_cost": 10.0,
        "preparation_time_minutes": 6,
        "shelf_life_hours": 5.0,
        "food_popularity_score": 7.6,
    }
    assert (
        client.post("/api/v1/foods/", json=new_food, headers=cust_headers).status_code
        == 403
    )

    # Manager creates food
    created = client.post("/api/v1/foods/", json=new_food, headers=manager_headers)
    assert created.status_code == 201
    assert created.json()["food_id"] == "F010"

    # Duplicate food_id rejected
    dup = client.post("/api/v1/foods/", json=new_food, headers=manager_headers)
    assert dup.status_code == 409

    # Update food
    upd = client.put(
        "/api/v1/foods/F010",
        json={"selling_price": 28.0},
        headers=manager_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["selling_price"] == 28.0

    # Soft delete food
    deact = client.delete("/api/v1/foods/F010", headers=manager_headers)
    assert deact.status_code == 200
    fetched = client.get("/api/v1/foods/F010")
    assert fetched.status_code == 200
    assert fetched.json()["is_available"] is False


def test_food_validation_errors(client, seed_users):
    manager_headers = auth_headers_for(seed_users["manager"])

    # Negative price
    bad_price = {
        "food_id": "F777",
        "food_name": "Bad Food",
        "food_category": "Snack",
        "selling_price": -10,
    }
    assert (
        client.post("/api/v1/foods/", json=bad_price, headers=manager_headers).status_code
        == 422
    )

    # Cost > selling price
    bad_cost = {
        "food_id": "F778",
        "food_name": "Loss Food",
        "food_category": "Snack",
        "selling_price": 20,
        "preparation_cost": 50,
    }
    assert (
        client.post("/api/v1/foods/", json=bad_cost, headers=manager_headers).status_code
        == 422
    )


def test_order_creation_multiple_items_and_idor_protection(
    client, db_session, seed_users, seed_catalog
):
    cust1_headers = auth_headers_for(seed_users["customer"])
    cust2_headers = auth_headers_for(seed_users["customer2"])
    staff_headers = auth_headers_for(seed_users["staff"])

    # Multiple items including duplicate food_id lines (2+1 Idli = 3 * 30 = 90; 2 * 50 = 100 -> 190)
    resp = client.post(
        "/api/v1/orders/",
        json={
            "payment_method": "UPI",
            "items": [
                {"food_id": "F001", "quantity": 2},
                {"food_id": "F002", "quantity": 2},
                {"food_id": "F001", "quantity": 1},
            ],
        },
        headers=cust1_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["total_amount"] == 190.0
    order_id = data["order_id"]

    # Owner can view detail
    detail = client.get(f"/api/v1/orders/{order_id}", headers=cust1_headers)
    assert detail.status_code == 200
    assert detail.json()["order"]["total_amount"] == 190.0
    assert len(detail.json()["items"]) == 2

    # Another customer CANNOT view customer1's order (IDOR prevention)
    idor = client.get(f"/api/v1/orders/{order_id}", headers=cust2_headers)
    assert idor.status_code == 403

    # Customer2 list orders only shows their own (0)
    c2_list = client.get("/api/v1/orders/", headers=cust2_headers)
    assert c2_list.status_code == 200
    assert c2_list.json()["total"] == 0

    # Customer cannot update order status
    assert (
        client.patch(
            f"/api/v1/orders/{order_id}/status",
            json={"order_status": "Completed"},
            headers=cust1_headers,
        ).status_code
        == 403
    )

    # Staff can update order status & payment status
    upd = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"order_status": "Completed", "payment_status": "Paid"},
        headers=staff_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["order_status"] == "Completed"
    assert upd.json()["payment_status"] == "Paid"

    # Cannot transition out of Completed
    invalid_trans = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"order_status": "Placed"},
        headers=staff_headers,
    )
    assert invalid_trans.status_code == 400


def test_sales_analytics_endpoints(client, seed_users, seed_catalog):
    customer_headers = auth_headers_for(seed_users["customer"])
    staff_headers = auth_headers_for(seed_users["staff"])

    created = client.post(
        "/api/v1/orders/",
        json={
            "payment_method": "UPI",
            "items": [{"food_id": "F001", "quantity": 2}],
        },
        headers=customer_headers,
    )
    assert created.status_code == 201
    order_id = created.json()["order_id"]

    paid = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"payment_status": "Paid"},
        headers=staff_headers,
    )
    assert paid.status_code == 200

    today = date.today().isoformat()
    by_date = client.get(
        f"/api/v1/sales/by-date?date={today}",
        headers=staff_headers,
    )
    assert by_date.status_code == 200
    assert by_date.json()["revenue"] == 60.0
    assert by_date.json()["orderCount"] == 1
    assert by_date.json()["paymentTotals"]["UPI / GPay"] == 60.0

    last_week = client.get("/api/v1/sales/last-week", headers=staff_headers)
    assert last_week.status_code == 200
    assert len(last_week.json()["days"]) == 7
    assert last_week.json()["days"][-1]["date"] == today

    prediction = client.post(
        "/api/v1/sales/predict",
        json={"target_date": today, "context": "regular", "weather": "normal"},
        headers=staff_headers,
    )
    assert prediction.status_code == 200
    assert prediction.json()["target"]["date"] == today
    assert len(prediction.json()["forecastDays"]) == 7


def test_order_rollback_on_unavailable_or_invalid_item(
    client, db_session, seed_users, seed_catalog
):
    cust_headers = auth_headers_for(seed_users["customer"])

    # Unavailable food F099 alongside valid F001 must fail cleanly with zero partial order
    resp = client.post(
        "/api/v1/orders/",
        json={
            "items": [
                {"food_id": "F001", "quantity": 2},
                {"food_id": "F099", "quantity": 1},
            ]
        },
        headers=cust_headers,
    )
    assert resp.status_code == 400
    assert db_session.query(Order).count() == 0

    # Invalid quantity 0 rejected
    resp_qty = client.post(
        "/api/v1/orders/",
        json={"items": [{"food_id": "F001", "quantity": 0}]},
        headers=cust_headers,
    )
    assert resp_qty.status_code == 422

    # Nonexistent food_id rejected
    resp_nf = client.post(
        "/api/v1/orders/",
        json={"items": [{"food_id": "F999", "quantity": 1}]},
        headers=cust_headers,
    )
    assert resp_nf.status_code == 404
