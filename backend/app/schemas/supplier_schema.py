from datetime import datetime

from pydantic import BaseModel, Field


class SupplierCreate(BaseModel):
    supplier_name: str = Field(min_length=2, max_length=150)
    contact_person: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15, pattern=r"^[0-9+\-\s()]{7,15}$")
    email: str | None = Field(
        default=None, max_length=150, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    address: str | None = Field(default=None, max_length=500)
    is_active: bool = True


class SupplierUpdate(BaseModel):
    supplier_name: str | None = Field(default=None, min_length=2, max_length=150)
    contact_person: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15, pattern=r"^[0-9+\-\s()]{7,15}$")
    email: str | None = Field(
        default=None, max_length=150, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    address: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class SupplierResponse(BaseModel):
    supplier_id: int
    supplier_name: str
    contact_person: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    is_active: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
