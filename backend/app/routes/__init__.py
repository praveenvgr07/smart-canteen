from app.routes.actual_demand import router as actual_demand_router
from app.routes.auth import router as auth_router
from app.routes.calendar import router as calendar_router
from app.routes.dashboard import router as dashboard_router
from app.routes.expenses import router as expenses_router
from app.routes.food import router as food_router
from app.routes.inventory import router as inventory_router
from app.routes.orders import router as orders_router
from app.routes.prediction import router as prediction_router
from app.routes.suppliers import router as suppliers_router

__all__ = [
    "actual_demand_router",
    "auth_router",
    "calendar_router",
    "dashboard_router",
    "expenses_router",
    "food_router",
    "inventory_router",
    "orders_router",
    "prediction_router",
    "suppliers_router",
]
