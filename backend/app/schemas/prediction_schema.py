from datetime import date as dt_date
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

VALID_DAYS_OF_WEEK = {
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
}


class DemandPredictionInput(BaseModel):
    """Input schema aligned with the 29-feature demand model plus forecast date."""

    model_config = ConfigDict(extra="forbid")

    date: dt_date

    # Categorical features (8)
    day: int | str
    day_of_week: Literal[
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    ]
    semester: str = Field(min_length=1, max_length=50)
    food_id: str = Field(min_length=2, max_length=10)
    food_category: str = Field(min_length=1, max_length=50)
    cuisine: str = Field(min_length=1, max_length=50)
    meal_slot: Literal["breakfast", "lunch", "snacks", "beverages"]
    event_type: str | None = Field(default=None, max_length=50)

    # Numeric features (21)
    week_number: int = Field(ge=1, le=53)
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2020, le=2100)

    is_weekend: int = Field(ge=0, le=1)
    is_cultural_event: int = Field(ge=0, le=1)
    is_technical_event: int = Field(ge=0, le=1)
    is_sports_event: int = Field(ge=0, le=1)
    is_exam_day: int = Field(ge=0, le=1)
    is_placement_day: int = Field(ge=0, le=1)

    selling_price: float = Field(gt=0, le=100000)
    preparation_cost: float = Field(ge=0, le=100000)
    preparation_time_minutes: int = Field(ge=0, le=1440)
    shelf_life_hours: float = Field(gt=0, le=720)
    food_popularity_score: float = Field(ge=0, le=10)
    discount_percentage: float = Field(ge=0, le=100)
    ingredient_count: int = Field(ge=0, le=500)

    previous_day_demand: float = Field(ge=0, le=100000)
    previous_7_day_average_demand: float = Field(ge=0, le=100000)
    previous_30_day_average_demand: float = Field(ge=0, le=100000)
    previous_week_demand: float = Field(ge=0, le=1_000_000)
    previous_month_demand: float = Field(ge=0, le=5_000_000)

    @field_validator("day")
    @classmethod
    def validate_day(cls, v: int | str) -> str:
        try:
            day_int = int(v)
        except (TypeError, ValueError) as exc:
            raise ValueError("day must be an integer between 1 and 31") from exc
        if not 1 <= day_int <= 31:
            raise ValueError("day must be between 1 and 31")
        return str(day_int)


class BatchPredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[DemandPredictionInput] = Field(min_length=1, max_length=100)


class DemandPredictionResponse(BaseModel):
    forecast_id: int | None = None
    food_id: str
    forecast_date: dt_date
    meal_slot: str
    predicted_demand: int
    recommended_preparation: int
    model_name: str
    model_version: str
    created_at: datetime | None = None


class BatchPredictionResponse(BaseModel):
    predictions: list[DemandPredictionResponse]
    total: int
