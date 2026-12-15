from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.inventory_schema import (
    IngredientCreate,
    IngredientResponse,
    IngredientUpdate,
    StockTransaction,
    TransactionResponse,
)
from app.services import inventory_service
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/inventory", tags=["Inventory Management"])


@router.get(
    "/",
    response_model=PaginatedResponse[IngredientResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_inventory(
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = inventory_service.list_ingredients(
        db, is_active=is_active, search=search, limit=limit, offset=offset
    )
    return PaginatedResponse(items=items, total=total, limit=limit, offset=offset)


@router.get(
    "/low-stock",
    response_model=list[IngredientResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_low_stock(db: Session = Depends(get_db)):
    return inventory_service.get_low_stock_ingredients(db)


@router.post(
    "/ingredients",
    response_model=IngredientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def create_ingredient(data: IngredientCreate, db: Session = Depends(get_db)):
    return inventory_service.create_ingredient(db, data)


@router.put(
    "/ingredients/{ingredient_id}",
    response_model=IngredientResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def update_ingredient(
    ingredient_id: int, data: IngredientUpdate, db: Session = Depends(get_db)
):
    return inventory_service.update_ingredient(db, ingredient_id, data)


@router.post(
    "/transactions",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def record_transaction(data: StockTransaction, db: Session = Depends(get_db)):
    return inventory_service.record_stock_transaction(db, data)


@router.get(
    "/transactions",
    response_model=PaginatedResponse[TransactionResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_transactions(
    ingredient_id: int | None = Query(default=None, gt=0),
    transaction_type: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = inventory_service.list_transactions(
        db,
        ingredient_id=ingredient_id,
        transaction_type=transaction_type,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(items=items, total=total, limit=limit, offset=offset)
