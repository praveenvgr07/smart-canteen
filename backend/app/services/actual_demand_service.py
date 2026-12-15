import math
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import and_, func, text
from sqlalchemy.orm import Session

from app.models.demand import ActualDemand, DemandForecast
from app.models.food import FoodItem
from app.schemas.actual_demand_schema import (
    ActualDemandCreate,
    ActualDemandResponse,
    DemandComparisonItem,
    DemandPerformanceReport,
)


def record_actual_demand(db: Session, data: ActualDemandCreate) -> ActualDemandResponse:
    food = db.query(FoodItem).filter(FoodItem.food_id == data.food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food item '{data.food_id}' not found.",
        )

    meal_slot = data.meal_slot if data.meal_slot is not None else food.meal_slot

    try:
        db.execute(
            text(
                """
                INSERT INTO actual_demand (
                    food_id, demand_date, meal_slot, actual_quantity
                )
                VALUES (
                    :food_id, :demand_date, :meal_slot, :actual_quantity
                )
                ON DUPLICATE KEY UPDATE
                    actual_quantity = VALUES(actual_quantity),
                    recorded_at = CURRENT_TIMESTAMP
                """
            ),
            {
                "food_id": data.food_id,
                "demand_date": data.demand_date,
                "meal_slot": meal_slot,
                "actual_quantity": data.actual_quantity,
            },
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    query = db.query(ActualDemand).filter(
        ActualDemand.food_id == data.food_id,
        ActualDemand.demand_date == data.demand_date,
    )
    if meal_slot is None:
        query = query.filter(ActualDemand.meal_slot.is_(None))
    else:
        query = query.filter(ActualDemand.meal_slot == meal_slot)

    record = query.order_by(ActualDemand.actual_id.desc()).first()
    return ActualDemandResponse(
        actual_id=record.actual_id,
        food_id=record.food_id,
        food_name=food.food_name,
        demand_date=record.demand_date,
        meal_slot=record.meal_slot,
        actual_quantity=record.actual_quantity,
        recorded_at=record.recorded_at,
    )


def list_actual_demand(
    db: Session,
    food_id: str | None = None,
    meal_slot: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[ActualDemandResponse], int]:
    query = db.query(ActualDemand, FoodItem.food_name).join(
        FoodItem, ActualDemand.food_id == FoodItem.food_id
    )
    if food_id:
        query = query.filter(ActualDemand.food_id == food_id)
    if meal_slot:
        query = query.filter(ActualDemand.meal_slot == meal_slot)
    if start_date:
        query = query.filter(ActualDemand.demand_date >= start_date)
    if end_date:
        query = query.filter(ActualDemand.demand_date <= end_date)

    total = query.count()
    rows = (
        query.order_by(ActualDemand.demand_date.desc(), ActualDemand.actual_id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    items = [
        ActualDemandResponse(
            actual_id=ad.actual_id,
            food_id=ad.food_id,
            food_name=fname,
            demand_date=ad.demand_date,
            meal_slot=ad.meal_slot,
            actual_quantity=ad.actual_quantity,
            recorded_at=ad.recorded_at,
        )
        for ad, fname in rows
    ]
    return items, total


def get_demand_comparison_report(
    db: Session,
    food_id: str | None = None,
    meal_slot: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> DemandPerformanceReport:
    query = (
        db.query(DemandForecast, ActualDemand, FoodItem.food_name)
        .join(
            ActualDemand,
            and_(
                DemandForecast.food_id == ActualDemand.food_id,
                DemandForecast.forecast_date == ActualDemand.demand_date,
                func.coalesce(DemandForecast.meal_slot, "")
                == func.coalesce(ActualDemand.meal_slot, ""),
            ),
        )
        .join(FoodItem, DemandForecast.food_id == FoodItem.food_id)
    )

    if food_id:
        query = query.filter(DemandForecast.food_id == food_id)
    if meal_slot:
        query = query.filter(DemandForecast.meal_slot == meal_slot)
    if start_date:
        query = query.filter(DemandForecast.forecast_date >= start_date)
    if end_date:
        query = query.filter(DemandForecast.forecast_date <= end_date)

    rows = query.order_by(DemandForecast.forecast_date.desc()).all()

    records: list[DemandComparisonItem] = []
    abs_errors: list[int] = []
    sq_errors: list[int] = []
    errors: list[int] = []
    total_predicted = 0
    total_actual = 0

    for df_row, ad_row, food_name in rows:
        err = ad_row.actual_quantity - df_row.predicted_demand
        abs_err = abs(err)
        sq_err = err * err
        pct_err = (
            round((abs_err / ad_row.actual_quantity) * 100.0, 2)
            if ad_row.actual_quantity > 0
            else None
        )

        errors.append(err)
        abs_errors.append(abs_err)
        sq_errors.append(sq_err)
        total_predicted += df_row.predicted_demand
        total_actual += ad_row.actual_quantity

        records.append(
            DemandComparisonItem(
                food_id=df_row.food_id,
                food_name=food_name,
                demand_date=ad_row.demand_date,
                meal_slot=ad_row.meal_slot,
                predicted_demand=df_row.predicted_demand,
                recommended_preparation=df_row.recommended_preparation,
                actual_quantity=ad_row.actual_quantity,
                error=err,
                absolute_error=abs_err,
                squared_error=sq_err,
                percentage_error=pct_err,
            )
        )

    n = len(records)
    mae = round(sum(abs_errors) / n, 4) if n > 0 else None
    rmse = round(math.sqrt(sum(sq_errors) / n), 4) if n > 0 else None
    mbe = round(sum(errors) / n, 4) if n > 0 else None

    return DemandPerformanceReport(
        total_compared_records=n,
        mae=mae,
        rmse=rmse,
        mean_bias_error=mbe,
        total_predicted=total_predicted,
        total_actual=total_actual,
        records=records,
    )
