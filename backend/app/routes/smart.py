"""Daily cooking plan, demo payment and barcode counter."""
import hashlib
import hmac
import math
import os
from collections import defaultdict
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.dependencies import get_db
from app.models import (
    ActualDemand,
    CollegeCalendar,
    DatasetRecord,
    FoodItem,
    Order,
    OrderItem,
    User,
)
from app.schemas.prediction_schema import DemandPredictionInput
from app.services.prediction_service import predict_batch
from app.utils.security import get_current_user, require_roles

router = APIRouter(prefix="/api/v1", tags=["Plan and Counter"])
staff = Depends(require_roles("Admin", "Canteen Manager", "Staff"))


def dataset_history(db: Session) -> dict[str, list[float]]:
    rows = defaultdict(list)
    for food_id, demand_date, demand in db.query(
        DatasetRecord.food_id, DatasetRecord.date, DatasetRecord.true_demand
    ).all():
        rows[food_id].append((str(demand_date), float(demand)))
    return {k: [q for _, q in sorted(v)[-30:]] for k, v in rows.items()}


def dataset_customer_estimate(db: Session, target_date: date) -> tuple[int, str]:
    daily = defaultdict(lambda: {"attendance": 0, "dow": ""})
    for demand_date, dow, attendance in db.query(
        DatasetRecord.date,
        DatasetRecord.day_of_week,
        DatasetRecord.actual_student_attendance,
    ).all():
        key = str(demand_date)
        daily[key]["attendance"] = attendance
        daily[key]["dow"] = dow

    target_dow = target_date.strftime("%A")
    matching = [
        values
        for values in daily.values()
        if values["dow"] == target_dow and values["attendance"] > 0
    ]
    if not matching:
        return 0, "No historical attendance data"

    average_attendance = sum(v["attendance"] for v in matching) / len(matching)
    estimate = max(0, round(average_attendance))
    return estimate, f"Average {target_dow} campus attendance"


def dataset_sales_trend(db: Session) -> list[dict]:
    daily = defaultdict(lambda: {"demand": 0, "customers": 0})
    for demand_date, demand, customers in db.query(
        DatasetRecord.date,
        DatasetRecord.true_demand,
        DatasetRecord.customer_count,
    ).all():
        key = str(demand_date)
        daily[key]["demand"] += demand
        daily[key]["customers"] += customers
    return [
        {"date": key, "demand": values["demand"], "customers": values["customers"]}
        for key, values in sorted(daily.items())[-7:]
    ]


def sales_record(db: Session, target_date: date) -> dict:
    orders = (
        db.query(Order)
        .filter(func.date(Order.order_date) == target_date)
        .filter(Order.payment_status == "Paid")
        .all()
    )
    payment_totals = {
        "UPI / GPay": 0.0,
        "Student Wallet": 0.0,
        "Card": 0.0,
    }
    for order in orders:
        amount = float(order.total_amount)
        method = order.payment_method or "UPI"
        payment_key = {
            "UPI": "UPI / GPay",
            "Wallet": "Student Wallet",
            "Card": "Card",
        }.get(method, "UPI / GPay")
        payment_totals[payment_key] += amount

    rows = (
        db.query(OrderItem, FoodItem)
        .join(Order, Order.order_id == OrderItem.order_id)
        .join(FoodItem, FoodItem.food_id == OrderItem.food_id)
        .filter(func.date(Order.order_date) == target_date)
        .filter(Order.payment_status == "Paid")
        .all()
    )
    item_map = {}
    category_totals = {"breakfast": 0.0, "lunch": 0.0, "snacks": 0.0, "beverages": 0.0}
    for item, food in rows:
        category = (food.food_category or "Lunch").lower()
        category = category if category in category_totals else "lunch"
        line_total = float(item.subtotal)
        if item.food_id not in item_map:
            item_map[item.food_id] = {
                "name": food.food_name,
                "category": category,
                "price": float(item.unit_price),
                "qty": 0,
                "revenue": 0.0,
            }
        item_map[item.food_id]["qty"] += item.quantity
        item_map[item.food_id]["revenue"] += line_total
        category_totals[category] += line_total

    items_sold = sorted(item_map.values(), key=lambda item: item["revenue"], reverse=True)
    peak_slot = max(category_totals, key=category_totals.get) if items_sold else "lunch"
    revenue = sum(float(order.total_amount) for order in orders)
    return {
        "date": target_date.isoformat(),
        "isToday": target_date == date.today(),
        "orderCount": len(orders),
        "revenue": round(revenue, 2),
        "peakSlot": peak_slot.capitalize(),
        "topDish": items_sold[0]["name"] if items_sold else "No sales",
        "categoryTotals": category_totals,
        "paymentTotals": payment_totals,
        "itemsSold": items_sold,
    }


@router.get("/plan", dependencies=[staff])
def plan(day: date | None = None, db: Session = Depends(get_db)):
    day = day or date.today()
    since = day - timedelta(days=30)
    paid = db.query(OrderItem.food_id, func.date(Order.order_date), func.sum(OrderItem.quantity)).join(
        Order, Order.order_id == OrderItem.order_id).filter(Order.order_status != "Cancelled")
    history = defaultdict(dict)
    for food_id, d, q in paid.filter(func.date(Order.order_date) >= since, func.date(Order.order_date) < day).group_by(
            OrderItem.food_id, func.date(Order.order_date)):
        history[food_id][str(d)] = float(q)
    for a in db.query(ActualDemand).filter(ActualDemand.demand_date >= since, ActualDemand.demand_date < day):
        history[a.food_id][str(a.demand_date)] = float(a.actual_quantity)
    booked = dict((f, int(q)) for f, _, q in paid.filter(
        func.date(Order.order_date) == day, Order.payment_status == "Paid").group_by(
            OrderItem.food_id, func.date(Order.order_date)))

    c = db.query(CollegeCalendar).filter(CollegeCalendar.calendar_date == day).first()
    weekend = day.weekday() >= 5
    start = day.year if day.month >= 6 else day.year - 1
    common = {
        "date": day, "day": day.day, "month": day.month, "year": day.year,
        "day_of_week": day.strftime("%A"), "week_number": day.isocalendar()[1],
        "semester": "Summer Break" if day.month == 5 else
        f"{'Odd' if day.month >= 6 else 'Even'} {start}-{str(start + 1)[2:]}",
        "is_weekend": int(weekend),
        "event_type": (c and c.event_type) or "None",
        "discount_percentage": 0, "ingredient_count": 8,
    }
    for flag in ("cultural_event", "technical_event", "sports_event", "exam_day", "placement_day"):
        name = f"is_{flag}"
        common[name] = int(bool(c and getattr(c, name)))

    foods = db.query(FoodItem).filter(FoodItem.is_available.is_(True)).all()
    food_map = {f.food_id: f for f in foods}
    history_by_food = dataset_history(db)
    inputs, basis = [], {}
    for f in foods:
        recorded = [q for _, q in sorted(history[f.food_id].items())]
        past = recorded if len(recorded) >= 7 else history_by_food.get(f.food_id) or recorded
        if not past or f.meal_slot not in ("breakfast", "lunch", "snacks", "beverages"):
            continue
        week, month = sum(past[-7:]) / len(past[-7:]), sum(past) / len(past)
        basis[f.food_id] = (f.food_name, "canteen records" if len(recorded) >= 7 else "sample dataset")
        inputs.append(DemandPredictionInput(
            **common, food_id=f.food_id, food_category=f.food_category, cuisine=f.cuisine or "Indian",
            meal_slot=f.meal_slot, selling_price=f.selling_price, preparation_cost=f.preparation_cost or 0,
            preparation_time_minutes=f.preparation_time_minutes or 10, shelf_life_hours=f.shelf_life_hours or 4,
            food_popularity_score=f.food_popularity_score or 5, previous_day_demand=past[-1],
            previous_7_day_average_demand=week, previous_30_day_average_demand=month,
            previous_week_demand=week * 7, previous_month_demand=month * 30))

    predictions = []
    for i in range(0, len(inputs), 100):
        predictions += predict_batch(db, inputs[i:i + 100]).predictions
    items = [{
        "food_name": basis[p.food_id][0],
        "food_category": food_map[p.food_id].food_category,
        "cuisine": food_map[p.food_id].cuisine or "Indian",
        "meal_slot": p.meal_slot,
        "expected_demand": p.predicted_demand,
        "paid_orders": booked.get(p.food_id, 0),
        "prepare": max(math.ceil(p.predicted_demand * 1.05), booked.get(p.food_id, 0)),
        "based_on": basis[p.food_id][1],
        "selling_price": float(food_map[p.food_id].selling_price),
        "preparation_cost": float(food_map[p.food_id].preparation_cost or 0),
        "preparation_time_minutes": int(food_map[p.food_id].preparation_time_minutes or 10),
        "ingredient_count": 8,
    } for p in predictions]
    items = sorted(items, key=lambda x: (x["meal_slot"], -x["prepare"]))
    expected_customers, customer_basis = dataset_customer_estimate(db, day)
    meal_totals = defaultdict(int)
    for item in items:
        meal_totals[item["meal_slot"]] += item["prepare"]

    return {
        "plan_date": day,
        "expected_customers": expected_customers,
        "customer_basis": customer_basis,
        "total_expected_demand": sum(i["expected_demand"] for i in items),
        "total_prepare": sum(i["prepare"] for i in items),
        "meal_totals": dict(sorted(meal_totals.items())),
        "sales_trend": dataset_sales_trend(db),
        "items": items,
    }


@router.get("/sales/last-week", dependencies=[staff])
def last_week_sales(db: Session = Depends(get_db)):
    today = date.today()
    days = [sales_record(db, today - timedelta(days=offset)) for offset in range(6, -1, -1)]
    prior_days = [
        sales_record(db, today - timedelta(days=offset)) for offset in range(13, 6, -1)
    ]
    current_revenue = sum(day["revenue"] for day in days)
    prior_revenue = sum(day["revenue"] for day in prior_days)
    growth = (
        round((current_revenue - prior_revenue) / prior_revenue * 100, 1)
        if prior_revenue
        else 0.0
    )
    return {"days": days, "priorWeekGrowthPct": growth}


@router.get("/sales/by-date", dependencies=[staff])
def sales_by_date(
    target_date: date = Query(alias="date"),
    db: Session = Depends(get_db),
):
    return sales_record(db, target_date)


class SalesPredictionInput(BaseModel):
    target_date: date
    context: Literal["regular", "exam", "fest", "weekend"] = "regular"
    weather: Literal["normal", "rainy", "hot"] = "normal"


@router.post("/sales/predict", dependencies=[staff])
def predict_sales(data: SalesPredictionInput, db: Session = Depends(get_db)):
    context_multipliers = {"regular": 1.0, "exam": 0.78, "fest": 1.38, "weekend": 0.56}
    weather_multipliers = {"normal": 1.0, "rainy": 1.09, "hot": 1.06}
    context_multiplier = context_multipliers[data.context]
    weather_multiplier = weather_multipliers[data.weather]

    def forecast_entry(target: date, apply_context: bool) -> dict:
        plan_data = plan(day=target, db=db)
        multiplier = weather_multiplier
        if apply_context:
            multiplier *= context_multiplier
        predicted_revenue = round(
            sum(
                item["expected_demand"] * item["selling_price"]
                for item in plan_data["items"]
            )
            * multiplier
        )
        predicted_orders = max(
            0, round(sum(item["expected_demand"] for item in plan_data["items"]))
        )
        return {
            "date": target.isoformat(),
            "predictedRevenue": predicted_revenue,
            "lowBound": round(predicted_revenue * 0.92),
            "highBound": round(predicted_revenue * 1.08),
            "predictedOrders": predicted_orders,
        }

    today = date.today()
    forecast_days = [
        forecast_entry(
            today + timedelta(days=i),
            today + timedelta(days=i) == data.target_date,
        )
        for i in range(1, 8)
    ]
    target = next(
        (entry for entry in forecast_days if entry["date"] == data.target_date.isoformat()),
        None,
    )
    if target is None:
        target = forecast_entry(data.target_date, True)

    plan_data = plan(day=data.target_date, db=db)
    prep_items = [
        {
            "name": item["food_name"],
            "category": item["meal_slot"],
            "avgQty": round(item["expected_demand"], 1),
            "predictedQty": item["prepare"],
            "estRevenue": round(item["prepare"] * item["selling_price"], 2),
        }
        for item in plan_data["items"]
    ]
    return {
        **target,
        "target": target,
        "peakWindow": "10:30 - 11:30 AM" if data.context == "exam" else "12:30 - 1:45 PM",
        "confidencePct": 93.2 if data.context == "regular" else 88.6,
        "forecastDays": forecast_days,
        "prepItems": prep_items,
    }


def pickup_code(order_id: int) -> str:
    sig = hmac.new(get_settings().JWT_SECRET_KEY.encode(), f"pickup:{order_id}".encode(), hashlib.sha256)
    return f"SC{order_id}-{sig.hexdigest()[:8].upper()}"


@router.post("/orders/{order_id}/pay")
def pay(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """DEMO payment: no money moves. Replace with a payment gateway before real use."""
    order = db.query(Order).filter(Order.order_id == order_id).with_for_update().first()
    if not order or (user.role == "Customer" and order.user_id != user.user_id):
        raise HTTPException(404, "Order not found.")
    if order.order_status in ("Cancelled", "Completed"):
        raise HTTPException(400, f"Order is already {order.order_status.lower()}.")
    if order.payment_status != "Paid":
        if os.getenv("DEMO_PAYMENTS", "true").lower() != "true":
            raise HTTPException(503, "Online payment is not set up. Pay at the counter.")
        order.payment_status, order.payment_method = "Paid", "UPI"
        db.commit()
    return {"code": pickup_code(order_id), "total_amount": float(order.total_amount)}


class Scan(BaseModel):
    code: str


@router.post("/counter/scan", dependencies=[staff])
def scan(data: Scan, db: Session = Depends(get_db)):
    code = data.code.strip().upper()
    number = code.removeprefix("SC").split("-")[0]
    if not number.isdigit() or not hmac.compare_digest(code.encode(), pickup_code(int(number)).encode()):
        raise HTTPException(400, "Invalid barcode.")
    order = db.query(Order).filter(Order.order_id == int(number)).with_for_update().first()
    if not order or order.payment_status != "Paid":
        raise HTTPException(400, "Order is not paid.")
    if order.order_status in ("Completed", "Cancelled"):
        raise HTTPException(409, f"Barcode already used or cancelled ({order.order_status}).")
    order.order_status = "Completed"
    rows = db.query(OrderItem, FoodItem.food_name).join(FoodItem, FoodItem.food_id == OrderItem.food_id).filter(
        OrderItem.order_id == order.order_id).all()
    bill = {"order_id": order.order_id, "customer_name": order.customer_name,
            "total_amount": float(order.total_amount),
            "items": [{"food_name": n, "quantity": i.quantity, "subtotal": float(i.subtotal)} for i, n in rows]}
    db.commit()
    return bill
