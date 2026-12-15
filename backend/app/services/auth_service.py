import os
from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth_schema import (
    AdminUserCreate,
    AdminUserUpdate,
    CustomerRegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from app.utils.security import create_access_token, hash_password, verify_password


def register_customer(db: Session, data: CustomerRegisterRequest) -> User:
    domains = [d.strip().lower() for d in os.getenv("COLLEGE_EMAIL_DOMAINS", "").split(",") if d.strip()]
    if domains and data.email.lower().split("@")[-1] not in domains:
        raise HTTPException(status_code=400, detail=f"Use your college email (@{', @'.join(domains)}).")
    existing = (
        db.query(User)
        .filter(or_(User.username == data.username, User.email == data.email))
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered.",
        )

    user = User(
        username=data.username,
        email=data.email,
        full_name=data.full_name,
        password_hash=hash_password(data.password),
        role="Customer",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, data: LoginRequest) -> TokenResponse:
    user = (
        db.query(User)
        .filter(
            or_(
                User.username == data.username_or_email,
                User.email == data.username_or_email,
            )
        )
        .first()
    )

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username/email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated.",
        )

    token, expires_in = create_access_token(
        subject=str(user.user_id),
        role=user.role,
        username=user.username,
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",  # noqa: S106
        expires_in=expires_in,
        user=UserResponse.model_validate(user),
    )


def create_user_by_admin(db: Session, data: AdminUserCreate) -> User:
    existing = (
        db.query(User)
        .filter(or_(User.username == data.username, User.email == data.email))
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists.",
        )

    user = User(
        username=data.username,
        email=data.email,
        full_name=data.full_name,
        password_hash=hash_password(data.password),
        role=data.role,
        is_active=data.is_active,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def list_users(
    db: Session, role: str | None = None, limit: int = 50, offset: int = 0
) -> tuple[list[User], int]:
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    total = query.count()
    items = query.order_by(User.user_id.asc()).offset(offset).limit(limit).all()
    return items, total


def update_user_by_admin(db: Session, user_id: int, data: AdminUserUpdate) -> User:
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )

    if "email" in updates:
        dup = (
            db.query(User)
            .filter(User.email == updates["email"], User.user_id != user_id)
            .first()
        )
        if dup:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email is already in use."
            )

    for field, value in updates.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user
