from sqlalchemy import TIMESTAMP, Boolean, Column, Integer, Numeric, String, text
from sqlalchemy.orm import relationship

from app.database.database import Base


class FoodItem(Base):
    __tablename__ = "food_items"

    food_id = Column(String(10), primary_key=True)
    food_name = Column(String(100), nullable=False)
    food_category = Column(String(50), nullable=False)
    cuisine = Column(String(50), nullable=True)
    meal_slot = Column(String(30), nullable=True)
    selling_price = Column(Numeric(10, 2), nullable=False)
    preparation_cost = Column(Numeric(10, 2), nullable=True)
    preparation_time_minutes = Column(Integer, nullable=True)
    shelf_life_hours = Column(Numeric(5, 2), nullable=True)
    food_popularity_score = Column(Numeric(4, 2), nullable=True)
    is_available = Column(Boolean, nullable=True, server_default=text("1"))
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    order_items = relationship("OrderItem", back_populates="food")
    forecasts = relationship("DemandForecast", back_populates="food")
    actual_demands = relationship("ActualDemand", back_populates="food")
