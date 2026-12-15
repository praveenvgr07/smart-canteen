from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

OrderStatus = Literal["Placed", "Preparing", "Ready", "Completed", "Cancelled"]
PaymentStatus = Literal["Pending", "Paid", "Failed", "Refunded"]
PaymentMethod = Literal["Cash", "UPI", "Card", "Wallet"]


class OrderItemInput(BaseModel):
    food_id: str = Field(min_length=1, max_length=10)
    quantity: int = Field(gt=0, le=500)


class OrderCreate(BaseModel):
    customer_name: str | None = Field(default=None, min_length=1, max_length=100)
    payment_method: PaymentMethod | None = "Cash"
    notes: str | None = Field(default=None, max_length=500)
    items: list[OrderItemInput] = Field(min_length=1, max_length=50)


class OrderStatusUpdate(BaseModel):
    order_status: OrderStatus | None = None
    payment_status: PaymentStatus | None = None
    notes: str | None = Field(default=None, max_length=500)


class OrderItemResponse(BaseModel):
    order_item_id: int | None = None
    food_id: str
    food_name: str | None = None
    quantity: int
    unit_price: float
    subtotal: float


class OrderResponse(BaseModel):
    order_id: int
    order_date: datetime | None = None
    user_id: int | None = None
    customer_name: str | None = None
    total_amount: float
    payment_method: str | None = None
    payment_status: str | None = None
    order_status: str | None = None
    notes: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class OrderCreateResponse(BaseModel):
    message: str
    order_id: int
    total_amount: float
    order_status: str
    payment_status: str


class OrderDetailResponse(BaseModel):
    order: OrderResponse
    items: list[OrderItemResponse]
