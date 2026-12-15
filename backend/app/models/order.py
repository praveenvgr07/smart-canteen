from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    Column,
    Computed,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_date = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    user_id = Column(BigInteger, ForeignKey("users.user_id"), nullable=True)
    customer_name = Column(String(100), nullable=True)
    total_amount = Column(Numeric(10, 2), nullable=False, server_default=text("0.00"))
    payment_method = Column(String(30), nullable=True)
    payment_status = Column(String(30), nullable=True, server_default="Pending")
    order_status = Column(String(30), nullable=True, server_default="Placed")
    notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    order_item_id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(BigInteger, ForeignKey("orders.order_id"), nullable=False)
    food_id = Column(String(10), ForeignKey("food_items.food_id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(
        Numeric(10, 2),
        Computed("quantity * unit_price", persisted=True),
    )
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    order = relationship("Order", back_populates="items")
    food = relationship("FoodItem", back_populates="order_items")
