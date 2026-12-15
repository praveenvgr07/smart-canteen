from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class FoodCreate(BaseModel):
    food_id: str = Field(min_length=2, max_length=10, pattern=r"^[A-Za-z0-9_-]+$")
    food_name: str = Field(min_length=1, max_length=100)
    food_category: str = Field(min_length=1, max_length=50)
    cuisine: str | None = Field(default=None, max_length=50)
    meal_slot: str | None = Field(default=None, max_length=30)
    selling_price: float = Field(gt=0, le=100000)
    preparation_cost: float | None = Field(default=None, ge=0, le=100000)
    preparation_time_minutes: int | None = Field(default=None, ge=0, le=1440)
    shelf_life_hours: float | None = Field(default=None, gt=0, le=720)
    food_popularity_score: float | None = Field(default=None, ge=0, le=10)
    is_available: bool = True

    @model_validator(mode="after")
    def check_price_vs_cost(self):
        if (
            self.preparation_cost is not None
            and self.preparation_cost > self.selling_price
        ):
            raise ValueError("preparation_cost cannot exceed selling_price")
        return self


class FoodUpdate(BaseModel):
    food_name: str | None = Field(default=None, min_length=1, max_length=100)
    food_category: str | None = Field(default=None, min_length=1, max_length=50)
    cuisine: str | None = Field(default=None, max_length=50)
    meal_slot: str | None = Field(default=None, max_length=30)
    selling_price: float | None = Field(default=None, gt=0, le=100000)
    preparation_cost: float | None = Field(default=None, ge=0, le=100000)
    preparation_time_minutes: int | None = Field(default=None, ge=0, le=1440)
    shelf_life_hours: float | None = Field(default=None, gt=0, le=720)
    food_popularity_score: float | None = Field(default=None, ge=0, le=10)
    is_available: bool | None = None


class FoodResponse(BaseModel):
    food_id: str
    food_name: str
    food_category: str
    cuisine: str | None = None
    meal_slot: str | None = None
    selling_price: float
    preparation_cost: float | None = None
    preparation_time_minutes: int | None = None
    shelf_life_hours: float | None = None
    food_popularity_score: float | None = None
    is_available: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
