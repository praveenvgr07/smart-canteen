from datetime import date, datetime

from pydantic import BaseModel, Field


class ExpenseCreate(BaseModel):
    expense_name: str = Field(min_length=1, max_length=150)
    expense_category: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0, le=10_000_000)
    expense_date: date
    description: str | None = Field(default=None, max_length=500)


class ExpenseUpdate(BaseModel):
    expense_name: str | None = Field(default=None, min_length=1, max_length=150)
    expense_category: str | None = Field(default=None, min_length=1, max_length=50)
    amount: float | None = Field(default=None, gt=0, le=10_000_000)
    expense_date: date | None = None
    description: str | None = Field(default=None, max_length=500)


class ExpenseResponse(BaseModel):
    expense_id: int
    expense_name: str
    expense_category: str | None = None
    amount: float
    expense_date: date
    description: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class CategoryExpenseTotal(BaseModel):
    expense_category: str
    total_amount: float
    count: int


class ExpenseSummaryResponse(BaseModel):
    total_expenses: float
    daily_expenses: float
    monthly_expenses: float
    target_date: date
    by_category: list[CategoryExpenseTotal]
