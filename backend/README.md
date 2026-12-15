# Smart College Canteen Management System — Backend API

FastAPI + SQLAlchemy + MySQL 8.0 + Scikit-learn backend for managing canteen operations, inventory, suppliers, expenses, college calendar, authentication/RBAC, and ML-driven demand forecasting.

## Architecture

- `app/main.py`: FastAPI application factory, lifespan startup/shutdown, security headers, request size limits, CORS, and router registration.
- `app/config.py`: Environment-driven configuration loaded from `.env` (no hardcoded secrets).
- `app/database/`: SQLAlchemy engine, session dependency injection (`get_db`), and non-destructive schema migrations (`ensure_schema`).
- `app/models/`: SQLAlchemy ORM models mapped to `smart_canteen` tables (`users`, `food_items`, `suppliers`, `ingredients`, `inventory_transactions`, `orders`, `order_items`, `college_calendar`, `demand_forecasts`, `actual_demand`, `expenses`).
- `app/schemas/`: Pydantic v2 request/response schemas with strict validation.
- `app/services/`: Business logic and ML pipeline inference (`model_loader.py`, `prediction_service.py`, etc.).
- `app/routes/`: Versioned `/api/v1/*` endpoints with role-based access control.
- `app/utils/`: Argon2 password hashing, JWT authentication, RBAC (`require_roles`), sliding-window rate limiter, secret-redacting logger, and centralized exception handlers.
- `tests/`: Automated `pytest` suite running against an isolated `smart_canteen_test` database.

Setup: see ../README.md

## Running Locally

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Interactive Swagger docs are enabled at `/docs` when `ENVIRONMENT=development` and disabled automatically when `ENVIRONMENT=production`.

## Running Tests & Security Checks

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -v
..\.venv\Scripts\python.exe -m bandit -r app -ll
..\.venv\Scripts\python.exe -m ruff check app tests
```
