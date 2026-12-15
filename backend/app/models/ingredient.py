from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    ingredient_id = Column(Integer, primary_key=True, autoincrement=True)
    ingredient_name = Column(String(100), nullable=False)
    unit = Column(String(20), nullable=False)
    current_stock = Column(Numeric(10, 2), nullable=True, server_default=text("0.00"))
    minimum_stock_level = Column(Numeric(10, 2), nullable=True, server_default=text("0.00"))
    unit_purchase_cost = Column(Numeric(10, 2), nullable=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"), nullable=True)
    is_active = Column(Boolean, nullable=True, server_default=text("1"))
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    supplier = relationship("Supplier", back_populates="ingredients")
    transactions = relationship("InventoryTransaction", back_populates="ingredient")


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"

    transaction_id = Column(BigInteger, primary_key=True, autoincrement=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.ingredient_id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"), nullable=True)
    transaction_type = Column(
        Enum("PURCHASE", "CONSUMPTION", "WASTAGE", "ADJUSTMENT", name="tx_type_enum"),
        nullable=False,
    )
    quantity = Column(Numeric(10, 2), nullable=False)
    unit_cost = Column(Numeric(10, 2), nullable=True)
    transaction_date = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    notes = Column(Text, nullable=True)

    ingredient = relationship("Ingredient", back_populates="transactions")
    supplier = relationship("Supplier", back_populates="transactions")
