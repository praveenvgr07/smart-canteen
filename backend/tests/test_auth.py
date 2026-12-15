from datetime import timedelta

from app.utils.security import create_access_token
from tests.conftest import auth_headers_for


def test_public_register_forces_customer_role(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": "student1",
            "email": "student1@college.edu",
            "full_name": "Student One",
            "password": "StrongPassword@123",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "student1"
    assert data["role"] == "Customer"
    assert "password_hash" not in data
    assert "password" not in data


def test_register_rejects_weak_password(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": "weakuser",
            "email": "weak@college.edu",
            "full_name": "Weak User",
            "password": "password",
        },
    )
    assert resp.status_code == 422


def test_login_success_and_me(client, seed_users):
    login_resp = client.post(
        "/api/v1/auth/login",
        json={
            "username_or_email": "cust_one",
            "password": "Customer@1234",
        },
    )
    assert login_resp.status_code == 200
    body = login_resp.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["role"] == "Customer"
    assert "password_hash" not in body["user"]

    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["username"] == "cust_one"


def test_login_invalid_credentials(client, seed_users):
    resp = client.post(
        "/api/v1/auth/login",
        json={
            "username_or_email": "cust_one",
            "password": "WrongPassword@99",
        },
    )
    assert resp.status_code == 401


def test_expired_and_tampered_jwt_rejected(client, seed_users):
    cust = seed_users["customer"]
    expired_token, _ = create_access_token(
        subject=str(cust.user_id),
        role=cust.role,
        username=cust.username,
        expires_delta=timedelta(seconds=-10),
    )
    resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert resp.status_code == 401

    tampered = expired_token[:-4] + "xxxx"
    resp2 = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tampered}"},
    )
    assert resp2.status_code == 401


def test_admin_only_user_management_rbac(client, seed_users):
    cust_headers = auth_headers_for(seed_users["customer"])
    staff_headers = auth_headers_for(seed_users["staff"])
    admin_headers = auth_headers_for(seed_users["admin"])

    payload = {
        "username": "newstaff",
        "email": "newstaff@canteen.test",
        "full_name": "New Staff",
        "password": "StaffUser@123",
        "role": "Staff",
    }

    assert client.post("/api/v1/auth/users", json=payload, headers=cust_headers).status_code == 403
    assert client.post("/api/v1/auth/users", json=payload, headers=staff_headers).status_code == 403

    created = client.post("/api/v1/auth/users", json=payload, headers=admin_headers)
    assert created.status_code == 201
    assert created.json()["role"] == "Staff"
    uid = created.json()["user_id"]

    listed = client.get("/api/v1/auth/users", headers=admin_headers)
    assert listed.status_code == 200
    assert listed.json()["total"] >= 6

    deactivated = client.patch(
        f"/api/v1/auth/users/{uid}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    # Deactivated user cannot log in
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "newstaff", "password": "StaffUser@123"},
    )
    assert login_resp.status_code == 403
