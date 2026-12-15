
from pydantic import BaseModel


class PopularFoodItem(BaseModel):
    food_id: str
    food_name: str
    food_category: str
    total_quantity_sold: int
    total_revenue: float


class WastageSummaryItem(BaseModel):
    ingredient_id: int
    ingredient_name: str
    unit: str
    total_wastage_quantity: float
    estimated_wastage_cost: float


class DashboardSummaryResponse(BaseModel):
    total_food_items: int
    available_food_items: int
    total_orders: int
    total_sales: float
    daily_revenue: float
    monthly_revenue: float
    total_ingredients: int
    low_stock_count: int
    total_predicted_demand_today: int
    total_actual_demand_today: int
    total_wastage_quantity: float
    total_wastage_cost: float
    daily_expenses: float
    monthly_expenses: float
    popular_food_items: list[PopularFoodItem]
