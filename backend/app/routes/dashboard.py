from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.actual_demand_schema import DemandPerformanceReport
from app.schemas.dashboard_schema import (
    DashboardSummaryResponse,
    PopularFoodItem,
    WastageSummaryItem,
)
from app.schemas.expense_schema import ExpenseSummaryResponse
from app.schemas.inventory_schema import IngredientResponse
from app.services import (
    actual_demand_service,
    dashboard_service,
    expense_service,
    inventory_service,
)
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard & Reports"])


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_dashboard_summary(
    target_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_dashboard_summary(db, target_date=target_date)


@router.get(
    "/popular-foods",
    response_model=list[PopularFoodItem],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_popular_foods(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_popular_food_items(db, limit=limit)


@router.get(
    "/wastage-summary",
    response_model=list[WastageSummaryItem],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_wastage_summary(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_wastage_summary(
        db, start_date=start_date, end_date=end_date
    )


@router.get(
    "/inventory-status",
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_inventory_status(db: Session = Depends(get_db)):
    all_items, total = inventory_service.list_ingredients(
        db, is_active=True, limit=200, offset=0
    )
    low_stock: list[IngredientResponse] = inventory_service.get_low_stock_ingredients(db)
    return {
        "total_active_ingredients": total,
        "low_stock_count": len(low_stock),
        "low_stock_ingredients": low_stock,
        "ingredients": all_items,
    }


@router.get(
    "/demand-accuracy",
    response_model=DemandPerformanceReport,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_demand_accuracy(
    food_id: str | None = Query(default=None, max_length=10),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return actual_demand_service.get_demand_comparison_report(
        db, food_id=food_id, start_date=start_date, end_date=end_date
    )


@router.get(
    "/expenses-summary",
    response_model=ExpenseSummaryResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_expenses_summary(
    target_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return expense_service.get_expense_summary(db, target_date=target_date)
