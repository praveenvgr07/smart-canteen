from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.calendar import CollegeCalendar
from app.schemas.calendar_schema import CalendarCreate, CalendarUpdate


def list_calendar_entries(
    db: Session,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[CollegeCalendar], int]:
    query = db.query(CollegeCalendar)
    if start_date:
        query = query.filter(CollegeCalendar.calendar_date >= start_date)
    if end_date:
        query = query.filter(CollegeCalendar.calendar_date <= end_date)
    total = query.count()
    items = (
        query.order_by(CollegeCalendar.calendar_date.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def get_calendar_by_date(db: Session, target_date: date) -> CollegeCalendar:
    entry = (
        db.query(CollegeCalendar)
        .filter(CollegeCalendar.calendar_date == target_date)
        .first()
    )
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Calendar entry for {target_date} not found.",
        )
    return entry


def create_calendar_entry(db: Session, data: CalendarCreate) -> CollegeCalendar:
    existing = (
        db.query(CollegeCalendar)
        .filter(CollegeCalendar.calendar_date == data.calendar_date)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Calendar entry for {data.calendar_date} already exists.",
        )
    entry = CollegeCalendar(**data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def update_calendar_entry(
    db: Session, target_date: date, data: CalendarUpdate
) -> CollegeCalendar:
    entry = get_calendar_by_date(db, target_date)
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update fields provided."
        )
    for field, value in updates.items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return entry
