from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.food import FoodItem
from app.schemas.food_schema import FoodCreate, FoodUpdate


def list_foods(
    db: Session,
    search: str | None = None,
    category: str | None = None,
    cuisine: str | None = None,
    meal_slot: str | None = None,
    is_available: bool | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[FoodItem], int]:
    query = db.query(FoodItem)

    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                FoodItem.food_name.ilike(pattern),
                FoodItem.food_id.ilike(pattern),
                FoodItem.food_category.ilike(pattern),
            )
        )
    if category:
        query = query.filter(FoodItem.food_category == category)
    if cuisine:
        query = query.filter(FoodItem.cuisine == cuisine)
    if meal_slot:
        query = query.filter(FoodItem.meal_slot == meal_slot)
    if is_available is not None:
        query = query.filter(FoodItem.is_available == is_available)

    total = query.count()
    items = query.order_by(FoodItem.food_name.asc()).offset(offset).limit(limit).all()
    return items, total


def get_food_by_id(db: Session, food_id: str) -> FoodItem:
    food = db.query(FoodItem).filter(FoodItem.food_id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found."
        )
    return food


def create_food(db: Session, data: FoodCreate) -> FoodItem:
    existing = db.query(FoodItem).filter(FoodItem.food_id == data.food_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Food item with ID '{data.food_id}' already exists.",
        )

    food = FoodItem(**data.model_dump())
    db.add(food)
    db.commit()
    db.refresh(food)
    return food


def update_food(db: Session, food_id: str, data: FoodUpdate) -> FoodItem:
    food = get_food_by_id(db, food_id)
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )

    new_selling_price = updates.get("selling_price", float(food.selling_price))
    new_prep_cost = updates.get(
        "preparation_cost",
        float(food.preparation_cost) if food.preparation_cost is not None else None,
    )
    if new_prep_cost is not None and new_prep_cost > new_selling_price:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="preparation_cost cannot exceed selling_price.",
        )

    for field, value in updates.items():
        setattr(food, field, value)

    db.commit()
    db.refresh(food)
    return food


def deactivate_food(db: Session, food_id: str) -> FoodItem:
    food = get_food_by_id(db, food_id)
    food.is_available = False
    db.commit()
    db.refresh(food)
    return food
