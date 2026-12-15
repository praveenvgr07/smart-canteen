from concurrent.futures import ThreadPoolExecutor

from tests.conftest import auth_headers_for


def test_supplier_crud_and_ingredient_association(client, seed_users, seed_catalog):
    manager_headers = auth_headers_for(seed_users["manager"])
    cust_headers = auth_headers_for(seed_users["customer"])

    # Customer forbidden
    assert client.get("/api/v1/suppliers/", headers=cust_headers).status_code == 403

    # Create supplier
    sup_resp = client.post(
        "/api/v1/suppliers/",
        json={
            "supplier_name": "Metro Spices",
            "contact_person": "Suresh",
            "phone": "9988776655",
            "email": "metro@example.com",
            "address": "Chennai",
        },
        headers=manager_headers,
    )
    assert sup_resp.status_code == 201
    sup_id = sup_resp.json()["supplier_id"]

    # Associate ingredient with new supplier
    ing_resp = client.post(
        "/api/v1/inventory/ingredients",
        json={
            "ingredient_name": "Turmeric Powder",
            "unit": "kg",
            "current_stock": 15.0,
            "minimum_stock_level": 5.0,
            "unit_purchase_cost": 180.0,
            "supplier_id": sup_id,
        },
        headers=manager_headers,
    )
    assert ing_resp.status_code == 201
    assert ing_resp.json()["supplier_name"] == "Metro Spices"

    # List supplier ingredients
    list_ing = client.get(f"/api/v1/suppliers/{sup_id}/ingredients", headers=manager_headers)
    assert list_ing.status_code == 200
    assert len(list_ing.json()) == 1

    # Associating with inactive supplier fails
    inactive_sup_id = seed_catalog["suppliers"][1].supplier_id
    bad_ing = client.post(
        "/api/v1/inventory/ingredients",
        json={
            "ingredient_name": "Cheese",
            "unit": "kg",
            "supplier_id": inactive_sup_id,
        },
        headers=manager_headers,
    )
    assert bad_ing.status_code == 400


def test_inventory_transactions_low_stock_and_negative_prevention(
    client, seed_users, seed_catalog
):
    staff_headers = auth_headers_for(seed_users["staff"])
    cust_headers = auth_headers_for(seed_users["customer"])

    rice_id = seed_catalog["ingredients"][0].ingredient_id  # 100kg, min 20kg
    milk_id = seed_catalog["ingredients"][1].ingredient_id  # 10L, min 15L (low stock)
    sup_id = seed_catalog["suppliers"][0].supplier_id

    # Customer cannot view or modify inventory
    assert client.get("/api/v1/inventory/", headers=cust_headers).status_code == 403

    # Low stock check finds Milk
    low = client.get("/api/v1/inventory/low-stock", headers=staff_headers)
    assert low.status_code == 200
    assert any(item["ingredient_id"] == milk_id for item in low.json())

    # Purchase +50 Rice -> 150
    p = client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "supplier_id": sup_id,
            "transaction_type": "PURCHASE",
            "quantity": 50,
            "unit_cost": 55,
            "notes": "Weekly restock",
        },
        headers=staff_headers,
    )
    assert p.status_code == 201
    assert p.json()["current_stock"] == 150.0

    # Consumption -30 Rice -> 120
    c = client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "transaction_type": "CONSUMPTION",
            "quantity": 30,
        },
        headers=staff_headers,
    )
    assert c.status_code == 201
    assert c.json()["current_stock"] == 120.0

    # Wastage -5 Rice -> 115
    w = client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "transaction_type": "WASTAGE",
            "quantity": 5,
            "notes": "Spoiled",
        },
        headers=staff_headers,
    )
    assert w.status_code == 201
    assert w.json()["current_stock"] == 115.0

    # Over-consumption rejected (prevent negative stock)
    over = client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "transaction_type": "CONSUMPTION",
            "quantity": 500,
        },
        headers=staff_headers,
    )
    assert over.status_code == 400

    # Adjustment SET to 100
    adj = client.post(
        "/api/v1/inventory/transactions",
        json={
            "ingredient_id": rice_id,
            "transaction_type": "ADJUSTMENT",
            "adjustment_mode": "SET",
            "quantity": 100,
            "notes": "Stock audit",
        },
        headers=staff_headers,
    )
    assert adj.status_code == 201
    assert adj.json()["current_stock"] == 100.0

    # Transaction history lists all 4 transactions
    hist = client.get(
        f"/api/v1/inventory/transactions?ingredient_id={rice_id}",
        headers=staff_headers,
    )
    assert hist.status_code == 200
    assert hist.json()["total"] == 4


def test_concurrent_inventory_consumption_never_goes_negative(
    client, seed_users, seed_catalog
):
    staff_headers = auth_headers_for(seed_users["staff"])
    # Milk has 10.0 L; launch 6 concurrent requests consuming 3.0 L each.
    # At most 3 requests (9.0 L) may succeed; at least 3 must fail with 400.
    milk_id = seed_catalog["ingredients"][1].ingredient_id

    def consume_3():
        return client.post(
            "/api/v1/inventory/transactions",
            json={
                "ingredient_id": milk_id,
                "transaction_type": "CONSUMPTION",
                "quantity": 3.0,
            },
            headers=staff_headers,
        ).status_code

    with ThreadPoolExecutor(max_workers=6) as pool:
        statuses = list(pool.map(lambda _: consume_3(), range(6)))

    successes = sum(1 for s in statuses if s == 201)
    failures = sum(1 for s in statuses if s == 400)
    assert successes == 3
    assert failures == 3

    inv = client.get("/api/v1/inventory/?search=Milk", headers=staff_headers)
    assert inv.status_code == 200
    assert inv.json()["items"][0]["current_stock"] == 1.0
