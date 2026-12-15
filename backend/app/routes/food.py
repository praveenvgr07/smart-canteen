from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.food_schema import FoodCreate, FoodResponse, FoodUpdate
from app.services import food_service
from app.utils.security import require_roles

router = APIRouter(prefix="/api/v1/foods", tags=["Food Management"])


@router.get("/", response_model=PaginatedResponse[FoodResponse])
def get_foods(
    search: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=50),
    cuisine: str | None = Query(default=None, max_length=50),
    meal_slot: str | None = Query(default=None, max_length=30),
    is_available: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = food_service.list_foods(
        db,
        search=search,
        category=category,
        cuisine=cuisine,
        meal_slot=meal_slot,
        is_available=is_available,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(
        items=[FoodResponse.model_validate(item) for item in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{food_id}", response_model=FoodResponse)
def get_food(food_id: str, db: Session = Depends(get_db)):
    return food_service.get_food_by_id(db, food_id)


@router.post(
    "/",
    response_model=FoodResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def create_food(data: FoodCreate, db: Session = Depends(get_db)):
    return food_service.create_food(db, data)


@router.put(
    "/{food_id}",
    response_model=FoodResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def update_food(food_id: str, data: FoodUpdate, db: Session = Depends(get_db)):
    return food_service.update_food(db, food_id, data)


@router.delete(
    "/{food_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def delete_food(food_id: str, db: Session = Depends(get_db)):
    food_service.deactivate_food(db, food_id)
    return MessageResponse(message=f"Food item '{food_id}' marked unavailable.")
