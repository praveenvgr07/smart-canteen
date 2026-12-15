from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.inventory_schema import IngredientResponse
from app.schemas.supplier_schema import (
    SupplierCreate,
    SupplierResponse,
    SupplierUpdate,
)
from app.services import supplier_service
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/suppliers", tags=["Supplier Management"])


@router.get(
    "/",
    response_model=PaginatedResponse[SupplierResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def list_suppliers(
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None, max_length=150),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = supplier_service.list_suppliers(
        db, is_active=is_active, search=search, limit=limit, offset=offset
    )
    return PaginatedResponse(
        items=[SupplierResponse.model_validate(s) for s in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{supplier_id}",
    response_model=SupplierResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    return supplier_service.get_supplier(db, supplier_id)


@router.post(
    "/",
    response_model=SupplierResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def create_supplier(data: SupplierCreate, db: Session = Depends(get_db)):
    return supplier_service.create_supplier(db, data)


@router.put(
    "/{supplier_id}",
    response_model=SupplierResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def update_supplier(
    supplier_id: int, data: SupplierUpdate, db: Session = Depends(get_db)
):
    return supplier_service.update_supplier(db, supplier_id, data)


@router.get(
    "/{supplier_id}/ingredients",
    response_model=list[IngredientResponse],
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def get_supplier_ingredients(supplier_id: int, db: Session = Depends(get_db)):
    sup = supplier_service.get_supplier(db, supplier_id)
    ings = supplier_service.get_supplier_ingredients(db, supplier_id)
    return [
        IngredientResponse(
            ingredient_id=i.ingredient_id,
            ingredient_name=i.ingredient_name,
            unit=i.unit,
            current_stock=float(i.current_stock or 0),
            minimum_stock_level=float(i.minimum_stock_level or 0),
            unit_purchase_cost=float(i.unit_purchase_cost)
            if i.unit_purchase_cost is not None
            else None,
            supplier_id=i.supplier_id,
            supplier_name=sup.supplier_name,
            is_active=bool(i.is_active),
            is_low_stock=float(i.current_stock or 0) <= float(i.minimum_stock_level or 0),
            created_at=i.created_at,
        )
        for i in ings
    ]
