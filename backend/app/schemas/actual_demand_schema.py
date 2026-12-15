from datetime import date, datetime

from pydantic import BaseModel, Field


class ActualDemandCreate(BaseModel):
    food_id: str = Field(min_length=2, max_length=10)
    demand_date: date
    meal_slot: str | None = Field(default=None, max_length=30)
    actual_quantity: int = Field(ge=0, le=100000)


class ActualDemandResponse(BaseModel):
    actual_id: int
    food_id: str
    food_name: str | None = None
    demand_date: date
    meal_slot: str | None = None
    actual_quantity: int
    recorded_at: datetime | None = None


class DemandComparisonItem(BaseModel):
    food_id: str
    food_name: str | None = None
    demand_date: date
    meal_slot: str | None = None
    predicted_demand: int
    recommended_preparation: int | None = None
    actual_quantity: int
    error: int
    absolute_error: int
    squared_error: int
    percentage_error: float | None = None


class DemandPerformanceReport(BaseModel):
    total_compared_records: int
    mae: float | None = None
    rmse: float | None = None
    mean_bias_error: float | None = None
    total_predicted: int
    total_actual: int
    records: list[DemandComparisonItem]
