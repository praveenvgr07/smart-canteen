from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.ingredient import Ingredient, InventoryTransaction
from app.models.supplier import Supplier
from app.schemas.inventory_schema import (
    IngredientCreate,
    IngredientResponse,
    IngredientUpdate,
    StockTransaction,
    TransactionResponse,
)


def _validate_supplier(db: Session, supplier_id: int | None) -> Supplier | None:
    if supplier_id is None:
        return None
    supplier = db.query(Supplier).filter(Supplier.supplier_id == supplier_id).first()
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplier with ID {supplier_id} not found.",
        )
    if not supplier.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Supplier '{supplier.supplier_name}' is inactive.",
        )
    return supplier


def _to_ingredient_response(ing: Ingredient, supplier_name: str | None) -> IngredientResponse:
    current = float(ing.current_stock or 0)
    minimum = float(ing.minimum_stock_level or 0)
    return IngredientResponse(
        ingredient_id=ing.ingredient_id,
        ingredient_name=ing.ingredient_name,
        unit=ing.unit,
        current_stock=current,
        minimum_stock_level=minimum,
        unit_purchase_cost=float(ing.unit_purchase_cost)
        if ing.unit_purchase_cost is not None
        else None,
        supplier_id=ing.supplier_id,
        supplier_name=supplier_name,
        is_active=bool(ing.is_active),
        is_low_stock=current <= minimum,
        created_at=ing.created_at,
    )


def list_ingredients(
    db: Session,
    is_active: bool | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[IngredientResponse], int]:
    query = db.query(Ingredient, Supplier.supplier_name).outerjoin(
        Supplier, Ingredient.supplier_id == Supplier.supplier_id
    )
    if is_active is not None:
        query = query.filter(Ingredient.is_active == is_active)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(Ingredient.ingredient_name.ilike(pattern))

    total = query.count()
    rows = (
        query.order_by(Ingredient.ingredient_name.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [_to_ingredient_response(ing, sname) for ing, sname in rows], total


def get_low_stock_ingredients(db: Session) -> list[IngredientResponse]:
    rows = (
        db.query(Ingredient, Supplier.supplier_name)
        .outerjoin(Supplier, Ingredient.supplier_id == Supplier.supplier_id)
        .filter(
            Ingredient.is_active.is_(True),
            Ingredient.current_stock <= Ingredient.minimum_stock_level,
        )
        .order_by(Ingredient.current_stock.asc())
        .all()
    )
    return [_to_ingredient_response(ing, sname) for ing, sname in rows]


def create_ingredient(db: Session, data: IngredientCreate) -> IngredientResponse:
    supplier = _validate_supplier(db, data.supplier_id)
    ing = Ingredient(**data.model_dump())
    db.add(ing)
    db.commit()
    db.refresh(ing)
    return _to_ingredient_response(ing, supplier.supplier_name if supplier else None)


def update_ingredient(
    db: Session, ingredient_id: int, data: IngredientUpdate
) -> IngredientResponse:
    ing = db.query(Ingredient).filter(Ingredient.ingredient_id == ingredient_id).first()
    if not ing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found."
        )

    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )

    if "supplier_id" in updates and updates["supplier_id"] is not None:
        _validate_supplier(db, updates["supplier_id"])

    for field, value in updates.items():
        setattr(ing, field, value)

    db.commit()
    db.refresh(ing)
    supplier_name = None
    if ing.supplier_id:
        sup = db.query(Supplier).filter(Supplier.supplier_id == ing.supplier_id).first()
        supplier_name = sup.supplier_name if sup else None
    return _to_ingredient_response(ing, supplier_name)


def record_stock_transaction(db: Session, data: StockTransaction) -> dict:
    try:
        ingredient = (
            db.query(Ingredient)
            .filter(Ingredient.ingredient_id == data.ingredient_id)
            .with_for_update()
            .first()
        )
        if not ingredient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found."
            )
        if not ingredient.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot record stock transaction for an inactive ingredient.",
            )

        if data.supplier_id is not None:
            _validate_supplier(db, data.supplier_id)

        current_stock = Decimal(str(ingredient.current_stock or 0))
        qty = Decimal(str(data.quantity))

        if data.transaction_type == "PURCHASE":
            new_stock = current_stock + qty
        elif data.transaction_type in ("CONSUMPTION", "WASTAGE"):
            if qty > current_stock:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Insufficient stock for this operation.",
                )
            new_stock = current_stock - qty
        else:
            # ADJUSTMENT
            mode = data.adjustment_mode or "SET"
            if mode == "SET":
                new_stock = qty
            elif mode == "DELTA_ADD":
                new_stock = current_stock + qty
            else:  # DELTA_SUBTRACT
                if qty > current_stock:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Insufficient stock for negative adjustment.",
                    )
                new_stock = current_stock - qty

        if new_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stock level cannot be negative.",
            )

        tx = InventoryTransaction(
            ingredient_id=data.ingredient_id,
            supplier_id=data.supplier_id,
            transaction_type=data.transaction_type,
            quantity=qty,
            unit_cost=Decimal(str(data.unit_cost)) if data.unit_cost is not None else None,
            notes=data.notes,
        )
        db.add(tx)
        ingredient.current_stock = new_stock
        db.commit()
        db.refresh(tx)

        return {
            "message": "Stock updated successfully",
            "transaction_id": tx.transaction_id,
            "ingredient_id": data.ingredient_id,
            "transaction_type": data.transaction_type,
            "previous_stock": float(current_stock),
            "current_stock": float(new_stock),
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


def list_transactions(
    db: Session,
    ingredient_id: int | None = None,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[TransactionResponse], int]:
    query = (
        db.query(
            InventoryTransaction,
            Ingredient.ingredient_name,
            Supplier.supplier_name,
        )
        .join(Ingredient, InventoryTransaction.ingredient_id == Ingredient.ingredient_id)
        .outerjoin(Supplier, InventoryTransaction.supplier_id == Supplier.supplier_id)
    )

    if ingredient_id is not None:
        query = query.filter(InventoryTransaction.ingredient_id == ingredient_id)
    if transaction_type:
        query = query.filter(InventoryTransaction.transaction_type == transaction_type)
    if start_date:
        query = query.filter(
            func.date(InventoryTransaction.transaction_date) >= start_date
        )
    if end_date:
        query = query.filter(
            func.date(InventoryTransaction.transaction_date) <= end_date
        )

    total = query.count()
    rows = (
        query.order_by(
            InventoryTransaction.transaction_date.desc(),
            InventoryTransaction.transaction_id.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = [
        TransactionResponse(
            transaction_id=tx.transaction_id,
            ingredient_id=tx.ingredient_id,
            ingredient_name=ing_name,
            supplier_id=tx.supplier_id,
            supplier_name=sup_name,
            transaction_type=tx.transaction_type,
            quantity=float(tx.quantity),
            unit_cost=float(tx.unit_cost) if tx.unit_cost is not None else None,
            transaction_date=tx.transaction_date,
            notes=tx.notes,
        )
        for tx, ing_name, sup_name in rows
    ]
    return items, total
