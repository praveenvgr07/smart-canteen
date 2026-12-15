from datetime import date

from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.models.demand import ActualDemand, DemandForecast
from app.models.expense import Expense
from app.models.food import FoodItem
from app.models.ingredient import Ingredient, InventoryTransaction
from app.models.order import Order, OrderItem
from app.schemas.dashboard_schema import (
    DashboardSummaryResponse,
    PopularFoodItem,
    WastageSummaryItem,
)


def get_popular_food_items(db: Session, limit: int = 10) -> list[PopularFoodItem]:
    rows = (
        db.query(
            FoodItem.food_id,
            FoodItem.food_name,
            FoodItem.food_category,
            func.coalesce(func.sum(OrderItem.quantity), 0).label("qty_sold"),
            func.coalesce(func.sum(OrderItem.subtotal), 0).label("rev"),
        )
        .join(OrderItem, FoodItem.food_id == OrderItem.food_id)
        .join(Order, OrderItem.order_id == Order.order_id)
        .filter(Order.order_status != "Cancelled")
        .group_by(FoodItem.food_id, FoodItem.food_name, FoodItem.food_category)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(limit)
        .all()
    )

    return [
        PopularFoodItem(
            food_id=fid,
            food_name=fname,
            food_category=fcat,
            total_quantity_sold=int(qty),
            total_revenue=round(float(rev), 2),
        )
        for fid, fname, fcat, qty, rev in rows
    ]


def get_wastage_summary(
    db: Session, start_date: date | None = None, end_date: date | None = None
) -> list[WastageSummaryItem]:
    query = (
        db.query(
            Ingredient.ingredient_id,
            Ingredient.ingredient_name,
            Ingredient.unit,
            func.coalesce(func.sum(InventoryTransaction.quantity), 0),
            func.coalesce(
                func.sum(
                    InventoryTransaction.quantity
                    * func.coalesce(
                        InventoryTransaction.unit_cost,
                        Ingredient.unit_purchase_cost,
                        0,
                    )
                ),
                0,
            ),
        )
        .join(
            InventoryTransaction,
            Ingredient.ingredient_id == InventoryTransaction.ingredient_id,
        )
        .filter(InventoryTransaction.transaction_type == "WASTAGE")
    )

    if start_date:
        query = query.filter(
            func.date(InventoryTransaction.transaction_date) >= start_date
        )
    if end_date:
        query = query.filter(
            func.date(InventoryTransaction.transaction_date) <= end_date
        )

    rows = (
        query.group_by(
            Ingredient.ingredient_id, Ingredient.ingredient_name, Ingredient.unit
        )
        .order_by(func.sum(InventoryTransaction.quantity).desc())
        .all()
    )

    return [
        WastageSummaryItem(
            ingredient_id=ing_id,
            ingredient_name=ing_name,
            unit=unit,
            total_wastage_quantity=round(float(qty), 2),
            estimated_wastage_cost=round(float(cost), 2),
        )
        for ing_id, ing_name, unit, qty, cost in rows
    ]


def get_dashboard_summary(
    db: Session, target_date: date | None = None
) -> DashboardSummaryResponse:
    ref_date = target_date or date.today()

    total_food_items = db.query(func.count(FoodItem.food_id)).scalar() or 0
    available_food_items = (
        db.query(func.count(FoodItem.food_id))
        .filter(FoodItem.is_available.is_(True))
        .scalar()
        or 0
    )

    non_cancelled_orders = db.query(Order).filter(Order.order_status != "Cancelled")
    total_orders = non_cancelled_orders.count()
    total_sales = float(
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(Order.order_status != "Cancelled")
        .scalar()
        or 0
    )

    daily_revenue = float(
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(
            Order.order_status != "Cancelled",
            func.date(Order.order_date) == ref_date,
        )
        .scalar()
        or 0
    )

    monthly_revenue = float(
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(
            Order.order_status != "Cancelled",
            extract("year", Order.order_date) == ref_date.year,
            extract("month", Order.order_date) == ref_date.month,
        )
        .scalar()
        or 0
    )

    total_ingredients = (
        db.query(func.count(Ingredient.ingredient_id))
        .filter(Ingredient.is_active.is_(True))
        .scalar()
        or 0
    )
    low_stock_count = (
        db.query(func.count(Ingredient.ingredient_id))
        .filter(
            Ingredient.is_active.is_(True),
            Ingredient.current_stock <= Ingredient.minimum_stock_level,
        )
        .scalar()
        or 0
    )

    total_predicted_today = int(
        db.query(func.coalesce(func.sum(DemandForecast.predicted_demand), 0))
        .filter(DemandForecast.forecast_date == ref_date)
        .scalar()
        or 0
    )
    total_actual_today = int(
        db.query(func.coalesce(func.sum(ActualDemand.actual_quantity), 0))
        .filter(ActualDemand.demand_date == ref_date)
        .scalar()
        or 0
    )

    wastage_items = get_wastage_summary(db)
    total_wastage_qty = round(sum(w.total_wastage_quantity for w in wastage_items), 2)
    total_wastage_cost = round(sum(w.estimated_wastage_cost for w in wastage_items), 2)

    daily_expenses = float(
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.expense_date == ref_date)
        .scalar()
        or 0
    )
    monthly_expenses = float(
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(
            extract("year", Expense.expense_date) == ref_date.year,
            extract("month", Expense.expense_date) == ref_date.month,
        )
        .scalar()
        or 0
    )

    popular_foods = get_popular_food_items(db, limit=5)

    return DashboardSummaryResponse(
        total_food_items=int(total_food_items),
        available_food_items=int(available_food_items),
        total_orders=int(total_orders),
        total_sales=round(total_sales, 2),
        daily_revenue=round(daily_revenue, 2),
        monthly_revenue=round(monthly_revenue, 2),
        total_ingredients=int(total_ingredients),
        low_stock_count=int(low_stock_count),
        total_predicted_demand_today=total_predicted_today,
        total_actual_demand_today=total_actual_today,
        total_wastage_quantity=total_wastage_qty,
        total_wastage_cost=total_wastage_cost,
        daily_expenses=round(daily_expenses, 2),
        monthly_expenses=round(monthly_expenses, 2),
        popular_food_items=popular_foods,
    )
