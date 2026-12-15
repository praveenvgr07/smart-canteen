from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.actual_demand_schema import (
    ActualDemandCreate,
    ActualDemandResponse,
    DemandPerformanceReport,
)
from app.schemas.common import PaginatedResponse
from app.services import actual_demand_service
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/actual-demand", tags=["Actual Demand"])


@router.post(
    "/",
    response_model=ActualDemandResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def record_actual_demand(
    data: ActualDemandCreate,
    db: Session = Depends(get_db),
):
    return actual_demand_service.record_actual_demand(db, data)


@router.get(
    "/",
    response_model=PaginatedResponse[ActualDemandResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def list_actual_demand(
    food_id: str | None = Query(default=None, max_length=10),
    meal_slot: str | None = Query(default=None, max_length=30),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = actual_demand_service.list_actual_demand(
        db,
        food_id=food_id,
        meal_slot=meal_slot,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(items=items, total=total, limit=limit, offset=offset)


@router.get(
    "/comparison",
    response_model=DemandPerformanceReport,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def compare_actual_vs_predicted(
    food_id: str | None = Query(default=None, max_length=10),
    meal_slot: str | None = Query(default=None, max_length=30),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return actual_demand_service.get_demand_comparison_report(
        db,
        food_id=food_id,
        meal_slot=meal_slot,
        start_date=start_date,
        end_date=end_date,
    )
