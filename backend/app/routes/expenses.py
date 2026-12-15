from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.expense_schema import (
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSummaryResponse,
    ExpenseUpdate,
)
from app.services import expense_service
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/expenses", tags=["Expense Management"])


@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db)):
    return expense_service.create_expense(db, data)


@router.get(
    "/",
    response_model=PaginatedResponse[ExpenseResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def list_expenses(
    category: str | None = Query(default=None, max_length=50),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = expense_service.list_expenses(
        db,
        category=category,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(
        items=[ExpenseResponse.model_validate(e) for e in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/summary",
    response_model=ExpenseSummaryResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_expense_summary(
    target_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return expense_service.get_expense_summary(db, target_date=target_date)


@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    return expense_service.get_expense(db, expense_id)


@router.put(
    "/{expense_id}",
    response_model=ExpenseResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def update_expense(
    expense_id: int, data: ExpenseUpdate, db: Session = Depends(get_db)
):
    return expense_service.update_expense(db, expense_id, data)


@router.delete(
    "/{expense_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense_service.delete_expense(db, expense_id)
    return MessageResponse(message="Expense deleted successfully.")
