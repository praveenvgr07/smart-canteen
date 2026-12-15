from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.schemas.expense_schema import (
    CategoryExpenseTotal,
    ExpenseCreate,
    ExpenseSummaryResponse,
    ExpenseUpdate,
)


def create_expense(db: Session, data: ExpenseCreate) -> Expense:
    expense = Expense(
        expense_name=data.expense_name,
        expense_category=data.expense_category,
        amount=Decimal(str(data.amount)),
        expense_date=data.expense_date,
        description=data.description,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def list_expenses(
    db: Session,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Expense], int]:
    query = db.query(Expense)
    if category:
        query = query.filter(Expense.expense_category == category)
    if start_date:
        query = query.filter(Expense.expense_date >= start_date)
    if end_date:
        query = query.filter(Expense.expense_date <= end_date)

    total = query.count()
    items = (
        query.order_by(Expense.expense_date.desc(), Expense.expense_id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def get_expense(db: Session, expense_id: int) -> Expense:
    expense = db.query(Expense).filter(Expense.expense_id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense record not found."
        )
    return expense


def update_expense(db: Session, expense_id: int, data: ExpenseUpdate) -> Expense:
    expense = get_expense(db, expense_id)
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )
    if "amount" in updates and updates["amount"] is not None:
        updates["amount"] = Decimal(str(updates["amount"]))
    for field, value in updates.items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense_id: int) -> None:
    expense = get_expense(db, expense_id)
    db.delete(expense)
    db.commit()


def get_expense_summary(db: Session, target_date: date | None = None) -> ExpenseSummaryResponse:
    ref_date = target_date or date.today()

    total_expenses = float(db.query(func.coalesce(func.sum(Expense.amount), 0)).scalar() or 0)
    daily_expenses = float(
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.expense_date == ref_date)
        .scalar()
        or 0
    )
    monthly_expenses = float(
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(
            extract("year", Expense.expense_date) == ref_date.year,
            extract("month", Expense.expense_date) == ref_date.month,
        )
        .scalar()
        or 0
    )

    cat_rows = (
        db.query(
            func.coalesce(Expense.expense_category, "Uncategorized"),
            func.coalesce(func.sum(Expense.amount), 0),
            func.count(Expense.expense_id),
        )
        .group_by(func.coalesce(Expense.expense_category, "Uncategorized"))
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )

    by_category = [
        CategoryExpenseTotal(
            expense_category=cat,
            total_amount=round(float(amt), 2),
            count=int(cnt),
        )
        for cat, amt, cnt in cat_rows
    ]

    return ExpenseSummaryResponse(
        total_expenses=round(total_expenses, 2),
        daily_expenses=round(daily_expenses, 2),
        monthly_expenses=round(monthly_expenses, 2),
        target_date=ref_date,
        by_category=by_category,
    )
