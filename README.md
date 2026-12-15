# Smart Canteen Management System

React + Vite frontend, FastAPI backend, MySQL 8, scikit-learn demand model.
Needs Python 3.12+, Node 22+ and a running MySQL 8.

## First-time setup (Windows PowerShell, from this folder)

    python -m venv .venv
    .venv\Scripts\python -m pip install -r backend\requirements.txt
    # check backend\.env (copy backend\.env.example if missing)
    cd backend
    ..\.venv\Scripts\python setup_db.py
    cd ..\frontend
    npm install

`setup_db.py` creates anything missing, asks for an admin password if no admin exists
(username `admin`), and loads the menu plus all 40,000 dataset records if they are empty.
It never deletes data.

## Run (two terminals)

    cd backend;  ..\.venv\Scripts\python -m uvicorn app.main:app --port 8000
    cd frontend; npm run dev

Open http://localhost:5173. API docs: http://127.0.0.1:8000/docs.
If the API runs elsewhere, copy `frontend/.env.example` to `frontend/.env`,
set `VITE_API_BASE_URL` to the backend's `/api/v1` URL, and add the site to
`CORS_ORIGINS`.

## Tests

    cd backend; ..\.venv\Scripts\python -m pytest

Tests use a separate `smart_canteen_test` database.

## College mail, payment, barcode, cooking plan

- Set COLLEGE_EMAIL_DOMAINS in backend/.env to your college domain. Mail ownership is not verified.
- Payment is a DEMO: orders are marked paid and no money moves. Set DEMO_PAYMENTS=false to disable.
- A USB barcode scanner types into the Scan Counter page; each barcode works once.
- Demand Planning lists what to cook for any date. It uses database history and the
  imported dataset until a food has 7 days of canteen records.
- The dashboard predicts expected customers, total demand, and cooking quantities for
  a selected date. Working-day and holiday fields are not shown to the owner and are
  not inputs to the demand model.

## Actual demand

Enter actual demand daily to improve the plan. College Calendar entries are used automatically.
