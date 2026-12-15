from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

TransactionType = Literal["PURCHASE", "CONSUMPTION", "WASTAGE", "ADJUSTMENT"]
AdjustmentMode = Literal["SET", "DELTA_ADD", "DELTA_SUBTRACT"]


class IngredientCreate(BaseModel):
    ingredient_name: str = Field(min_length=1, max_length=100)
    unit: str = Field(min_length=1, max_length=20)
    current_stock: float = Field(default=0.0, ge=0, le=1_000_000)
    minimum_stock_level: float = Field(default=0.0, ge=0, le=1_000_000)
    unit_purchase_cost: float | None = Field(default=None, ge=0, le=1_000_000)
    supplier_id: int | None = Field(default=None, gt=0)
    is_active: bool = True


class IngredientUpdate(BaseModel):
    ingredient_name: str | None = Field(default=None, min_length=1, max_length=100)
    unit: str | None = Field(default=None, min_length=1, max_length=20)
    minimum_stock_level: float | None = Field(default=None, ge=0, le=1_000_000)
    unit_purchase_cost: float | None = Field(default=None, ge=0, le=1_000_000)
    supplier_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class IngredientResponse(BaseModel):
    ingredient_id: int
    ingredient_name: str
    unit: str
    current_stock: float
    minimum_stock_level: float
    unit_purchase_cost: float | None = None
    supplier_id: int | None = None
    supplier_name: str | None = None
    is_active: bool
    is_low_stock: bool = False
    created_at: datetime | None = None


class StockTransaction(BaseModel):
    ingredient_id: int = Field(gt=0)
    transaction_type: TransactionType
    quantity: float = Field(ge=0, le=1_000_000)
    adjustment_mode: AdjustmentMode | None = Field(default=None)
    unit_cost: float | None = Field(default=None, ge=0, le=1_000_000)
    supplier_id: int | None = Field(default=None, gt=0)
    notes: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_quantity_for_type(self):
        if self.transaction_type in ("PURCHASE", "CONSUMPTION", "WASTAGE"):
            if self.quantity <= 0:
                raise ValueError("quantity must be greater than 0 for PURCHASE, CONSUMPTION, and WASTAGE.")
        elif self.transaction_type == "ADJUSTMENT":
            mode = self.adjustment_mode or "SET"
            if mode in ("DELTA_ADD", "DELTA_SUBTRACT") and self.quantity <= 0:
                raise ValueError("quantity must be greater than 0 for delta stock adjustments.")
        return self


class TransactionResponse(BaseModel):
    transaction_id: int
    ingredient_id: int
    ingredient_name: str | None = None
    supplier_id: int | None = None
    supplier_name: str | None = None
    transaction_type: TransactionType
    quantity: float
    unit_cost: float | None = None
    transaction_date: datetime | None = None
    notes: str | None = None
