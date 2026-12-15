"""Create the database, tables, first admin and starter menu. Safe to re-run: never deletes data."""
import csv
import getpass
import os
from datetime import date

from sqlalchemy import create_engine, text

from app.config import PROJECT_ROOT, get_settings
from app.database.database import Base, SessionLocal, build_database_url, engine
from app.database.migrations import ensure_schema
from app.models import ActualDemand, DatasetRecord, FoodItem, User
from app.utils.security import hash_password, validate_password_strength

server = create_engine(build_database_url()._replace(database=None))
with server.begin() as c:
    c.execute(text(f"CREATE DATABASE IF NOT EXISTS `{get_settings().DB_NAME}` CHARACTER SET utf8mb4"))
Base.metadata.create_all(engine)
ensure_schema(engine)

with SessionLocal() as db:
    if not db.query(User).filter(User.role == "Admin").first():
        password = os.getenv("ADMIN_PASSWORD") or getpass.getpass("New admin password (8+, Aa1@): ")
        validate_password_strength(password)
        db.add(User(username="admin", email="admin@canteen.local", full_name="Canteen Admin",
                    password_hash=hash_password(password), role="Admin", is_active=True))
        print("Created user 'admin'.")
    with open(PROJECT_ROOT / "smart_canteen_dataset.csv", newline="", encoding="utf-8") as f:
        foods = {r["food_id"]: r for r in csv.DictReader(f)}
    existing_food_ids = {food_id for (food_id,) in db.query(FoodItem.food_id).all()}
    missing_foods = [r for food_id, r in foods.items() if food_id not in existing_food_ids]
    if missing_foods:
        keys = ["food_id", "food_name", "food_category", "cuisine", "meal_slot", "selling_price",
                "preparation_cost", "preparation_time_minutes", "shelf_life_hours", "food_popularity_score"]
        db.add_all(FoodItem(**{k: r[k] for k in keys}, is_available=True) for r in missing_foods)
        db.flush()
        print(f"Added {len(missing_foods)} missing menu items from the dataset.")

    if not db.query(DatasetRecord).first():
        with open(PROJECT_ROOT / "smart_canteen_dataset.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        records = [
            DatasetRecord(
                record_id=r["record_id"],
                date=date.fromisoformat(r["date"]),
                day_of_week=r["day_of_week"],
                food_id=r["food_id"],
                meal_slot=r["meal_slot"],
                true_demand=int(float(r["true_demand"])),
                customer_count=int(float(r["customer_count"])),
                actual_student_attendance=int(float(r["actual_student_attendance"])),
                payload=r,
            )
            for r in rows
        ]
        db.bulk_save_objects(records)
        print(f"Added {len(records)} complete dataset records.")

    if not db.query(ActualDemand).first():
        with open(PROJECT_ROOT / "smart_canteen_dataset.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        db.bulk_save_objects([
            ActualDemand(
                food_id=r["food_id"],
                demand_date=date.fromisoformat(r["date"]),
                meal_slot=r["meal_slot"],
                actual_quantity=int(float(r["true_demand"])),
            )
            for r in rows
        ])
        print(f"Added {len(rows)} historical demand records.")
    db.commit()
print("Database ready.")
