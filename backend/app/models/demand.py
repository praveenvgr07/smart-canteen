from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    Column,
    Date,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class DemandForecast(Base):
    __tablename__ = "demand_forecasts"
    __table_args__ = (
        UniqueConstraint("food_id", "forecast_date", "meal_slot", name="food_id"),
    )

    forecast_id = Column(BigInteger, primary_key=True, autoincrement=True)
    food_id = Column(String(10), ForeignKey("food_items.food_id"), nullable=False)
    forecast_date = Column(Date, nullable=False)
    meal_slot = Column(String(30), nullable=True)
    predicted_demand = Column(Integer, nullable=False)
    recommended_preparation = Column(Integer, nullable=True)
    model_name = Column(String(100), nullable=True, server_default="Random Forest")
    model_version = Column(String(20), nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    food = relationship("FoodItem", back_populates="forecasts")


class ActualDemand(Base):
    __tablename__ = "actual_demand"
    __table_args__ = (
        UniqueConstraint("food_id", "demand_date", "meal_slot", name="food_id"),
    )

    actual_id = Column(BigInteger, primary_key=True, autoincrement=True)
    food_id = Column(String(10), ForeignKey("food_items.food_id"), nullable=False)
    demand_date = Column(Date, nullable=False)
    meal_slot = Column(String(30), nullable=True)
    actual_quantity = Column(Integer, nullable=False)
    recorded_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    food = relationship("FoodItem", back_populates="actual_demands")
