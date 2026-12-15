from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.calendar_schema import (
    CalendarCreate,
    CalendarResponse,
    CalendarUpdate,
)
from app.schemas.common import PaginatedResponse
from app.services import calendar_service
from app.utils.security import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/calendar", tags=["College Calendar"])


@router.get(
    "/",
    response_model=PaginatedResponse[CalendarResponse],
    dependencies=[Depends(get_current_user)],
)
def list_calendar(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = calendar_service.list_calendar_entries(
        db, start_date=start_date, end_date=end_date, limit=limit, offset=offset
    )
    return PaginatedResponse(
        items=[CalendarResponse.model_validate(c) for c in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{target_date}",
    response_model=CalendarResponse,
    dependencies=[Depends(get_current_user)],
)
def get_calendar_date(target_date: date, db: Session = Depends(get_db)):
    return calendar_service.get_calendar_by_date(db, target_date)


@router.post(
    "/",
    response_model=CalendarResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def create_calendar_entry(data: CalendarCreate, db: Session = Depends(get_db)):
    return calendar_service.create_calendar_entry(db, data)


@router.put(
    "/{target_date}",
    response_model=CalendarResponse,
    dependencies=[Depends(require_roles("Admin", "Canteen Manager"))],
)
def update_calendar_entry(
    target_date: date, data: CalendarUpdate, db: Session = Depends(get_db)
):
    return calendar_service.update_calendar_entry(db, target_date, data)
