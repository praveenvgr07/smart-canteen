from collections import OrderedDict
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.food import FoodItem
from app.models.order import Order, OrderItem
from app.models.user import User
from app.schemas.order_schema import (
    OrderCreate,
    OrderDetailResponse,
    OrderItemResponse,
    OrderResponse,
    OrderStatusUpdate,
)

ALLOWED_TRANSITIONS = {
    "Placed": {"Placed", "Preparing", "Ready", "Completed", "Cancelled"},
    "Preparing": {"Preparing", "Ready", "Completed", "Cancelled"},
    "Ready": {"Ready", "Completed", "Cancelled"},
    "Completed": {"Completed"},
    "Cancelled": {"Cancelled"},
}


def create_order(db: Session, data: OrderCreate, current_user: User) -> Order:
    # Aggregate duplicate food_ids in the same request cleanly
    merged_quantities: OrderedDict[str, int] = OrderedDict()
    for item in data.items:
        merged_quantities[item.food_id] = (
            merged_quantities.get(item.food_id, 0) + item.quantity
        )

    food_ids = list(merged_quantities.keys())
    foods = (
        db.query(FoodItem)
        .filter(FoodItem.food_id.in_(food_ids))
        .all()
    )
    food_map = {f.food_id: f for f in foods}

    for food_id in food_ids:
        food = food_map.get(food_id)
        if not food:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item '{food_id}' not found.",
            )
        if not food.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Food item '{food_id}' is currently unavailable.",
            )

    try:
        total = Decimal("0.00")
        order = Order(
            user_id=current_user.user_id,
            customer_name=data.customer_name or current_user.full_name,
            total_amount=Decimal("0.00"),
            payment_method=data.payment_method or "Cash",
            payment_status="Pending",
            order_status="Placed",
            notes=data.notes,
        )
        db.add(order)
        db.flush()

        for food_id, qty in merged_quantities.items():
            food = food_map[food_id]
            unit_price = Decimal(str(food.selling_price))
            total += unit_price * qty
            db.add(
                OrderItem(
                    order_id=order.order_id,
                    food_id=food_id,
                    quantity=qty,
                    unit_price=unit_price,
                )
            )

        order.total_amount = total
        db.commit()
        db.refresh(order)
        return order
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


def list_orders(
    db: Session,
    current_user: User,
    order_status: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Order], int]:
    query = db.query(Order)

    # Customers can only see their own orders (prevent IDOR)
    if current_user.role == "Customer":
        query = query.filter(Order.user_id == current_user.user_id)

    if order_status:
        query = query.filter(Order.order_status == order_status)

    total = query.count()
    items = (
        query.order_by(Order.order_date.desc(), Order.order_id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def get_order_detail(
    db: Session, order_id: int, current_user: User
) -> OrderDetailResponse:
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
        )

    if current_user.role == "Customer" and order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this order.",
        )

    rows = (
        db.query(OrderItem, FoodItem.food_name)
        .join(FoodItem, OrderItem.food_id == FoodItem.food_id)
        .filter(OrderItem.order_id == order_id)
        .all()
    )

    items = [
        OrderItemResponse(
            order_item_id=oi.order_item_id,
            food_id=oi.food_id,
            food_name=food_name,
            quantity=oi.quantity,
            unit_price=float(oi.unit_price),
            subtotal=float(oi.subtotal)
            if oi.subtotal is not None
            else float(oi.quantity * oi.unit_price),
        )
        for oi, food_name in rows
    ]

    return OrderDetailResponse(
        order=OrderResponse.model_validate(order),
        items=items,
    )


def update_order_status(
    db: Session, order_id: int, data: OrderStatusUpdate
) -> Order:
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
        )

    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )

    if "order_status" in updates:
        current_status = order.order_status or "Placed"
        allowed_next = ALLOWED_TRANSITIONS.get(current_status, set())
        if updates["order_status"] not in allowed_next:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot transition order from '{current_status}' to '{updates['order_status']}'.",
            )
        order.order_status = updates["order_status"]

    if "payment_status" in updates:
        order.payment_status = updates["payment_status"]

    if "notes" in updates:
        order.notes = updates["notes"]

    db.commit()
    db.refresh(order)
    return order
