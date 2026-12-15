from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.ingredient import Ingredient
from app.models.supplier import Supplier
from app.schemas.supplier_schema import SupplierCreate, SupplierUpdate


def list_suppliers(
    db: Session,
    is_active: bool | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Supplier], int]:
    query = db.query(Supplier)
    if is_active is not None:
        query = query.filter(Supplier.is_active == is_active)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(Supplier.supplier_name.ilike(pattern))

    total = query.count()
    items = query.order_by(Supplier.supplier_name.asc()).offset(offset).limit(limit).all()
    return items, total


def get_supplier(db: Session, supplier_id: int) -> Supplier:
    supplier = db.query(Supplier).filter(Supplier.supplier_id == supplier_id).first()
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found."
        )
    return supplier


def create_supplier(db: Session, data: SupplierCreate) -> Supplier:
    supplier = Supplier(**data.model_dump())
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


def update_supplier(db: Session, supplier_id: int, data: SupplierUpdate) -> Supplier:
    supplier = get_supplier(db, supplier_id)
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )

    for field, value in updates.items():
        setattr(supplier, field, value)

    db.commit()
    db.refresh(supplier)
    return supplier


def get_supplier_ingredients(db: Session, supplier_id: int) -> list[Ingredient]:
    get_supplier(db, supplier_id)
    return (
        db.query(Ingredient)
        .filter(Ingredient.supplier_id == supplier_id)
        .order_by(Ingredient.ingredient_name.asc())
        .all()
    )
