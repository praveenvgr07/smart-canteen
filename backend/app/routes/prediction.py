from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.prediction_schema import (
    BatchPredictionInput,
    BatchPredictionResponse,
    DemandPredictionInput,
    DemandPredictionResponse,
)
from app.services import prediction_service
from app.services.model_loader import get_demand_model
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/predictions", tags=["Demand Forecasting"])


@router.get(
    "/model-info",
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_model_metadata():
    bundle = get_demand_model()
    return {
        "model_label": bundle.model_label,
        "estimator_name": bundle.estimator_name,
        "model_version": bundle.model_version,
        "feature_count": len(bundle.feature_names),
        "numeric_features": list(bundle.numeric_features),
        "categorical_features": list(bundle.categorical_features),
        "sha256": bundle.sha256,
    }


@router.post(
    "/",
    response_model=DemandPredictionResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def predict_single_item(
    data: DemandPredictionInput,
    db: Session = Depends(get_db),
):
    return prediction_service.predict_single(db, data)


@router.post(
    "/batch",
    response_model=BatchPredictionResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def predict_multiple_items(
    data: BatchPredictionInput,
    db: Session = Depends(get_db),
):
    return prediction_service.predict_batch(db, data.items)


@router.get(
    "/",
    response_model=PaginatedResponse[DemandPredictionResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def list_historical_predictions(
    food_id: str | None = Query(default=None, max_length=10),
    meal_slot: str | None = Query(default=None, max_length=30),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = prediction_service.list_forecasts(
        db,
        food_id=food_id,
        meal_slot=meal_slot,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(
        items=[
            DemandPredictionResponse(
                forecast_id=row.forecast_id,
                food_id=row.food_id,
                forecast_date=row.forecast_date,
                meal_slot=row.meal_slot or "",
                predicted_demand=row.predicted_demand,
                recommended_preparation=row.recommended_preparation or row.predicted_demand,
                model_name=row.model_name or "Random Forest",
                model_version=row.model_version or "1.0",
                created_at=row.created_at,
            )
            for row in items
        ],
        total=total,
        limit=limit,
        offset=offset,
    )
