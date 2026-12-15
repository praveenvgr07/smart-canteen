import os
from datetime import date
from pathlib import Path

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

# Load base .env first (without printing or leaking secrets), then switch DB_NAME to test DB
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env", override=False)

os.environ["ENVIRONMENT"] = "testing"
os.environ["DB_NAME"] = "smart_canteen_test"
os.environ.setdefault("JWT_SECRET_KEY", "test_only_jwt_secret_key_that_is_at_least_32_characters_long")
os.environ["AUTH_RATE_LIMIT_REQUESTS"] = "100"
os.environ["AUTH_RATE_LIMIT_WINDOW_SECONDS"] = "60"

from app.config import get_settings

get_settings.cache_clear()

from app.database.database import Base
from app.database.dependencies import get_db
from app.main import create_app
from app.models import (  # noqa: F401
    ActualDemand,
    CollegeCalendar,
    DemandForecast,
    Expense,
    FoodItem,
    Ingredient,
    InventoryTransaction,
    Order,
    OrderItem,
    Supplier,
    User,
)
from app.utils.security import create_access_token, hash_password, rate_limiter

TEST_DB_NAME = "smart_canteen_test"


def _ensure_test_database() -> None:
    settings = get_settings()
    admin_url = URL.create(
        drivername="mysql+pymysql",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
    )
    admin_engine = create_engine(admin_url)
    with admin_engine.begin() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{TEST_DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci"
            )
        )
    admin_engine.dispose()


@pytest.fixture(scope="session")
def test_engine():
    _ensure_test_database()
    settings = get_settings()
    test_url = URL.create(
        drivername="mysql+pymysql",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=TEST_DB_NAME,
    )
    eng = create_engine(test_url, pool_pre_ping=True, pool_size=10, max_overflow=20)
    Base.metadata.drop_all(bind=eng)
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    eng.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    # Clean all tables before each test in FK-safe order
    with test_engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(text(f"TRUNCATE TABLE `{table.name}`"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(test_engine, db_session):
    rate_limiter.reset()
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    app = create_app()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def seed_users(db_session):
    users = {
        "admin": User(
            username="admin_user",
            email="admin@canteen.test",
            full_name="Admin User",
            password_hash=hash_password("Admin@1234"),
            role="Admin",
            is_active=True,
        ),
        "manager": User(
            username="manager_user",
            email="manager@canteen.test",
            full_name="Canteen Manager",
            password_hash=hash_password("Manager@1234"),
            role="Canteen Manager",
            is_active=True,
        ),
        "staff": User(
            username="staff_user",
            email="staff@canteen.test",
            full_name="Staff User",
            password_hash=hash_password("Staff@1234"),
            role="Staff",
            is_active=True,
        ),
        "customer": User(
            username="cust_one",
            email="cust1@canteen.test",
            full_name="Customer One",
            password_hash=hash_password("Customer@1234"),
            role="Customer",
            is_active=True,
        ),
        "customer2": User(
            username="cust_two",
            email="cust2@canteen.test",
            full_name="Customer Two",
            password_hash=hash_password("Customer@1234"),
            role="Customer",
            is_active=True,
        ),
    }
    for u in users.values():
        db_session.add(u)
    db_session.commit()
    for u in users.values():
        db_session.refresh(u)
    return users


def auth_headers_for(user: User) -> dict[str, str]:
    token, _ = create_access_token(
        subject=str(user.user_id),
        role=user.role,
        username=user.username,
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def seed_catalog(db_session):
    sup1 = Supplier(
        supplier_name="Fresh Farm Suppliers",
        contact_person="Arun",
        phone="9876543210",
        email="fresh@example.com",
        address="Salem",
        is_active=True,
    )
    sup2 = Supplier(
        supplier_name="Inactive Dairy",
        contact_person="Ravi",
        phone="9876543211",
        email="dairy@example.com",
        address="Salem",
        is_active=False,
    )
    db_session.add_all([sup1, sup2])
    db_session.flush()

    f1 = FoodItem(
        food_id="F001",
        food_name="Idli",
        food_category="Breakfast",
        cuisine="South Indian",
        meal_slot="breakfast",
        selling_price=30.00,
        preparation_cost=15.00,
        preparation_time_minutes=10,
        shelf_life_hours=4.0,
        food_popularity_score=9.1,
        is_available=True,
    )
    f2 = FoodItem(
        food_id="F002",
        food_name="Masala Dosa",
        food_category="Breakfast",
        cuisine="South Indian",
        meal_slot="breakfast",
        selling_price=50.00,
        preparation_cost=25.00,
        preparation_time_minutes=15,
        shelf_life_hours=3.0,
        food_popularity_score=8.8,
        is_available=True,
    )
    f3 = FoodItem(
        food_id="F051",
        food_name="Tea",
        food_category="Beverage",
        cuisine="Indian",
        meal_slot="beverages",
        selling_price=12.00,
        preparation_cost=4.00,
        preparation_time_minutes=4,
        shelf_life_hours=2.0,
        food_popularity_score=9.5,
        is_available=True,
    )
    f4 = FoodItem(
        food_id="F099",
        food_name="Seasonal Special",
        food_category="Snack",
        cuisine="Indian",
        meal_slot="snacks",
        selling_price=40.00,
        preparation_cost=20.00,
        preparation_time_minutes=8,
        shelf_life_hours=2.0,
        food_popularity_score=7.0,
        is_available=False,
    )
    db_session.add_all([f1, f2, f3, f4])

    ing1 = Ingredient(
        ingredient_name="Rice",
        unit="kg",
        current_stock=100.0,
        minimum_stock_level=20.0,
        unit_purchase_cost=55.0,
        supplier_id=sup1.supplier_id,
        is_active=True,
    )
    ing2 = Ingredient(
        ingredient_name="Milk",
        unit="litre",
        current_stock=10.0,
        minimum_stock_level=15.0,
        unit_purchase_cost=50.0,
        supplier_id=sup1.supplier_id,
        is_active=True,
    )
    db_session.add_all([ing1, ing2])
    db_session.commit()
    for obj in (sup1, sup2, f1, f2, f3, f4, ing1, ing2):
        db_session.refresh(obj)
    return {
        "suppliers": [sup1, sup2],
        "foods": [f1, f2, f3, f4],
        "ingredients": [ing1, ing2],
    }


def valid_prediction_payload(food_id: str = "F001", target_date: str | None = None) -> dict:
    d = target_date or date.today().isoformat()
    dt = date.fromisoformat(d)
    return {
        "date": d,
        "day": dt.day,
        "day_of_week": dt.strftime("%A"),
        "semester": "Odd 2025-26",
        "food_id": food_id,
        "food_category": "Breakfast",
        "cuisine": "South Indian",
        "meal_slot": "breakfast",
        "event_type": None,
        "week_number": dt.isocalendar().week,
        "month": dt.month,
        "year": dt.year,
        "is_weekend": 1 if dt.weekday() >= 5 else 0,
        "is_cultural_event": 0,
        "is_technical_event": 0,
        "is_sports_event": 0,
        "is_exam_day": 0,
        "is_placement_day": 0,
        "selling_price": 30.0,
        "preparation_cost": 15.0,
        "preparation_time_minutes": 10,
        "shelf_life_hours": 4.0,
        "food_popularity_score": 9.1,
        "discount_percentage": 0.0,
        "ingredient_count": 6,
        "previous_day_demand": 180.0,
        "previous_7_day_average_demand": 175.0,
        "previous_30_day_average_demand": 170.0,
        "previous_week_demand": 1225.0,
        "previous_month_demand": 5100.0,
    }
