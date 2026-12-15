from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.order_schema import (
    OrderCreate,
    OrderCreateResponse,
    OrderDetailResponse,
    OrderResponse,
    OrderStatusUpdate,
)
from app.services import order_service
from app.utils.security import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/orders", tags=["Order Management"])


@router.post("/", response_model=OrderCreateResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = order_service.create_order(db, data, current_user)
    return OrderCreateResponse(
        message="Order created successfully",
        order_id=order.order_id,
        total_amount=float(order.total_amount),
        order_status=order.order_status or "Placed",
        payment_status=order.payment_status or "Pending",
    )


@router.get("/", response_model=PaginatedResponse[OrderResponse])
def get_orders(
    order_status: str | None = Query(default=None, max_length=30),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = order_service.list_orders(
        db,
        current_user=current_user,
        order_status=order_status,
        limit=limit,
        offset=offset,
    )
    return PaginatedResponse(
        items=[OrderResponse.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{order_id}", response_model=OrderDetailResponse)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.get_order_detail(db, order_id, current_user)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager", "Staff"))],
)
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
):
    return order_service.update_order_status(db, order_id, data)
