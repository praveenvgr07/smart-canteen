import math
from datetime import date

import numpy as np
import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.demand import DemandForecast
from app.models.food import FoodItem
from app.schemas.prediction_schema import (
    BatchPredictionResponse,
    DemandPredictionInput,
    DemandPredictionResponse,
)
from app.services.model_loader import LoadedDemandModel, get_demand_model


def _prepare_dataframe(
    items: list[DemandPredictionInput], model_bundle: LoadedDemandModel
) -> pd.DataFrame:
    rows = []
    for item in items:
        raw = item.model_dump()
        raw.pop("date", None)
        # Ensure day is string matching OneHotEncoder categories ('1'..'31')
        raw["day"] = str(int(raw["day"]))
        # Normalize null optional categorical fields to np.nan for pipeline imputer
        val = raw.get("event_type")
        if val is None or (isinstance(val, str) and val.strip() == ""):
            raw["event_type"] = np.nan
        rows.append(raw)

    expected_cols = list(model_bundle.feature_names)
    missing = set(expected_cols) - set(rows[0].keys())
    unexpected = set(rows[0].keys()) - set(expected_cols)
    if missing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Missing required model features: {sorted(missing)}",
        )
    if unexpected:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Unexpected model features: {sorted(unexpected)}",
        )

    df = pd.DataFrame(rows, columns=expected_cols)

    for col in model_bundle.numeric_features:
        converted = pd.to_numeric(df[col], errors="raise")
        if converted.isna().any() or not np.isfinite(converted.to_numpy(dtype=float)).all():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Invalid numeric value for feature '{col}'.",
            )
        df[col] = converted.astype(float)

    for col in model_bundle.categorical_features:
        df[col] = df[col].astype(object)
        df[col] = df[col].where(df[col].notna(), np.nan)

    return df


def _validate_food_availability(db: Session, food_ids: set[str]) -> None:
    existing_foods = (
        db.query(FoodItem)
        .filter(FoodItem.food_id.in_(list(food_ids)))
        .all()
    )
    food_map = {f.food_id: f for f in existing_foods}
    for food_id in food_ids:
        food = food_map.get(food_id)
        if not food:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item '{food_id}' not found.",
            )
        if not food.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Food item '{food_id}' is currently unavailable.",
            )


def _upsert_forecasts(
    db: Session,
    items: list[DemandPredictionInput],
    raw_predictions: np.ndarray,
    model_bundle: LoadedDemandModel,
) -> list[DemandPredictionResponse]:
    responses: list[DemandPredictionResponse] = []

    try:
        for item, raw_pred in zip(items, raw_predictions, strict=True):
            pred_float = float(raw_pred)
            if not math.isfinite(pred_float):
                raise ValueError("Model returned a non-finite prediction.")

            predicted_demand = max(0, round(pred_float))
            recommended_preparation = math.ceil(predicted_demand * 1.05)

            db.execute(
                text(
                    """
                    INSERT INTO demand_forecasts (
                        food_id,
                        forecast_date,
                        meal_slot,
                        predicted_demand,
                        recommended_preparation,
                        model_name,
                        model_version
                    )
                    VALUES (
                        :food_id,
                        :forecast_date,
                        :meal_slot,
                        :predicted_demand,
                        :recommended_preparation,
                        :model_name,
                        :model_version
                    )
                    ON DUPLICATE KEY UPDATE
                        predicted_demand = VALUES(predicted_demand),
                        recommended_preparation = VALUES(recommended_preparation),
                        model_name = VALUES(model_name),
                        model_version = VALUES(model_version),
                        created_at = CURRENT_TIMESTAMP
                    """
                ),
                {
                    "food_id": item.food_id,
                    "forecast_date": item.date,
                    "meal_slot": item.meal_slot,
                    "predicted_demand": predicted_demand,
                    "recommended_preparation": recommended_preparation,
                    "model_name": model_bundle.model_label,
                    "model_version": model_bundle.model_version,
                },
            )

            row = (
                db.query(DemandForecast)
                .filter(
                    DemandForecast.food_id == item.food_id,
                    DemandForecast.forecast_date == item.date,
                    DemandForecast.meal_slot == item.meal_slot,
                )
                .first()
            )

            responses.append(
                DemandPredictionResponse(
                    forecast_id=row.forecast_id if row else None,
                    food_id=item.food_id,
                    forecast_date=item.date,
                    meal_slot=item.meal_slot,
                    predicted_demand=predicted_demand,
                    recommended_preparation=recommended_preparation,
                    model_name=model_bundle.model_label,
                    model_version=model_bundle.model_version,
                    created_at=row.created_at if row else None,
                )
            )

        db.commit()
        return responses
    except Exception:
        db.rollback()
        raise


def predict_single(
    db: Session,
    data: DemandPredictionInput,
    model_bundle: LoadedDemandModel | None = None,
) -> DemandPredictionResponse:
    bundle = model_bundle or get_demand_model()
    _validate_food_availability(db, {data.food_id})
    df = _prepare_dataframe([data], bundle)
    preds = bundle.pipeline.predict(df)
    results = _upsert_forecasts(db, [data], preds, bundle)
    return results[0]


def predict_batch(
    db: Session,
    items: list[DemandPredictionInput],
    model_bundle: LoadedDemandModel | None = None,
) -> BatchPredictionResponse:
    bundle = model_bundle or get_demand_model()
    _validate_food_availability(db, {item.food_id for item in items})
    df = _prepare_dataframe(items, bundle)
    preds = bundle.pipeline.predict(df)
    results = _upsert_forecasts(db, items, preds, bundle)
    return BatchPredictionResponse(predictions=results, total=len(results))


def list_forecasts(
    db: Session,
    food_id: str | None = None,
    meal_slot: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[DemandForecast], int]:
    query = db.query(DemandForecast)
    if food_id:
        query = query.filter(DemandForecast.food_id == food_id)
    if meal_slot:
        query = query.filter(DemandForecast.meal_slot == meal_slot)
    if start_date:
        query = query.filter(DemandForecast.forecast_date >= start_date)
    if end_date:
        query = query.filter(DemandForecast.forecast_date <= end_date)

    total = query.count()
    items = (
        query.order_by(
            DemandForecast.forecast_date.desc(), DemandForecast.forecast_id.desc()
        )
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total
