import logging

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.config import get_settings
from app.database.dependencies import get_db
from app.main import create_app
from app.utils.logging_config import SecretRedactingFilter
from tests.conftest import auth_headers_for


def test_unauthenticated_access_blocked(client):
    protected_gets = [
        "/api/v1/auth/me",
        "/api/v1/auth/users",
        "/api/v1/orders/",
        "/api/v1/inventory/",
        "/api/v1/suppliers/",
        "/api/v1/predictions/",
        "/api/v1/actual-demand/",
        "/api/v1/expenses/",
        "/api/v1/dashboard/summary",
    ]
    for path in protected_gets:
        resp = client.get(path)
        assert resp.status_code == 401, f"Expected 401 for {path}, got {resp.status_code}"


def test_sql_injection_attempts_safe(client, seed_users, seed_catalog):
    admin_headers = auth_headers_for(seed_users["admin"])

    sqli_payloads = [
        "' OR '1'='1",
        "'; DROP TABLE food_items; --",
        "1 UNION SELECT username, password_hash FROM users --",
    ]
    for payload in sqli_payloads:
        res = client.get(f"/api/v1/foods/?search={payload}")
        assert res.status_code == 200
        assert res.json()["total"] == 0

        login_res = client.post(
            "/api/v1/auth/login",
            json={"username_or_email": payload, "password": "AnyPassword@1"},
        )
        assert login_res.status_code == 401

    # Confirm food_items table still intact
    check = client.get("/api/v1/foods/", headers=admin_headers)
    assert check.status_code == 200
    assert check.json()["total"] == 4


def test_invalid_json_and_oversized_payload_rejected(client, seed_users):
    admin_headers = auth_headers_for(seed_users["admin"])

    # Invalid JSON body
    bad_json = client.post(
        "/api/v1/foods/",
        content=b"{invalid_json",
        headers={**admin_headers, "Content-Type": "application/json"},
    )
    assert bad_json.status_code == 422

    # Oversized body (> MAX_REQUEST_SIZE_BYTES = 1MB)
    huge_payload = b'{"x": "' + (b"a" * (1024 * 1024 + 50)) + b'"}'
    oversized = client.post(
        "/api/v1/foods/",
        content=huge_payload,
        headers={**admin_headers, "Content-Type": "application/json"},
    )
    assert oversized.status_code == 413


def test_security_headers_and_production_docs_disabled(client, monkeypatch):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "no-referrer"

    # Production mode disables /docs and /openapi.json
    monkeypatch.setenv("ENVIRONMENT", "production")
    get_settings.cache_clear()
    try:
        prod_app = create_app()
        with TestClient(prod_app) as prod_client:
            assert prod_client.get("/docs").status_code == 404
            assert prod_client.get("/openapi.json").status_code == 404
    finally:
        monkeypatch.setenv("ENVIRONMENT", "testing")
        get_settings.cache_clear()


def test_secret_redaction_filter_masks_passwords_and_tokens():
    filt = SecretRedactingFilter(extra_secrets=["SuperSecretDbPass!"])
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Connecting with SuperSecretDbPass! and Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.sig",
        args=(),
        exc_info=None,
    )
    filt.filter(record)
    assert "SuperSecretDbPass!" not in record.msg
    assert "eyJhbGciOiJIUzI1NiJ9" not in record.msg
    assert "[REDACTED]" in record.msg


def test_database_connection_failure_returns_503_without_leaking_secrets(client):
    app = client.app

    def broken_db():
        raise OperationalError("SELECT 1", {}, Exception("Access denied for user 'root'"))

    orig_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = broken_db
    try:
        resp = client.get("/api/v1/foods/")
        assert resp.status_code == 503
        body = resp.json()
        assert "Access denied" not in body["detail"]
        assert "password" not in body["detail"].lower()
    finally:
        if orig_override is not None:
            app.dependency_overrides[get_db] = orig_override


def test_rate_limit_on_login(client, seed_users, monkeypatch):
    monkeypatch.setenv("AUTH_RATE_LIMIT_REQUESTS", "3")
    monkeypatch.setenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60")
    get_settings.cache_clear()
    try:
        for _ in range(3):
            r = client.post(
                "/api/v1/auth/login",
                json={"username_or_email": "cust_one", "password": "WrongPassword@1"},
            )
            assert r.status_code == 401
        blocked = client.post(
            "/api/v1/auth/login",
            json={"username_or_email": "cust_one", "password": "WrongPassword@1"},
        )
        assert blocked.status_code == 429
    finally:
        monkeypatch.setenv("AUTH_RATE_LIMIT_REQUESTS", "100")
        get_settings.cache_clear()
