from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.auth_schema import (
    AdminUserCreate,
    AdminUserUpdate,
    CustomerRegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from app.schemas.common import PaginatedResponse
from app.services import auth_service
from app.utils.security import get_current_user, rate_limit_auth, require_roles

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication & Users"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_auth)],
)
def register_customer(
    data: CustomerRegisterRequest,
    db: Session = Depends(get_db),
):
    """Public self-registration endpoint (creates Customer accounts only)."""
    return auth_service.register_customer(db, data)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_auth)],
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    """Authenticate with username or email and password to receive a JWT access token."""
    return auth_service.authenticate_user(db, data)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return current_user


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin"))],
)
def create_user(
    data: AdminUserCreate,
    db: Session = Depends(get_db),
):
    """Admin-only endpoint to create accounts with any role."""
    return auth_service.create_user_by_admin(db, data)


@router.get(
    "/users",
    response_model=PaginatedResponse[UserResponse],
    dependencies=[Depends(require_roles("Admin"))],
)
def list_users(
    role: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = auth_service.list_users(db, role=role, limit=limit, offset=offset)
    return PaginatedResponse(
        items=[UserResponse.model_validate(u) for u in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.patch(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_roles("Admin"))],
)
def update_user(
    user_id: int,
    data: AdminUserUpdate,
    db: Session = Depends(get_db),
):
    return auth_service.update_user_by_admin(db, user_id, data)
