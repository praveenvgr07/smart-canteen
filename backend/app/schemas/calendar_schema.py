from datetime import date, datetime

from pydantic import BaseModel, Field


class CalendarCreate(BaseModel):
    calendar_date: date
    day_type: str = Field(default="Event Day", min_length=1, max_length=30)
    is_working_day: bool = True
    is_holiday: bool = False
    holiday_name: str | None = Field(default=None, max_length=100)
    event_type: str | None = Field(default=None, max_length=50)
    event_name: str | None = Field(default=None, max_length=150)
    is_cultural_event: bool = False
    is_technical_event: bool = False
    is_sports_event: bool = False
    is_exam_day: bool = False
    is_placement_day: bool = False
    description: str | None = Field(default=None, max_length=500)


class CalendarUpdate(BaseModel):
    day_type: str | None = Field(default=None, min_length=1, max_length=30)
    is_working_day: bool | None = None
    is_holiday: bool | None = None
    holiday_name: str | None = Field(default=None, max_length=100)
    event_type: str | None = Field(default=None, max_length=50)
    event_name: str | None = Field(default=None, max_length=150)
    is_cultural_event: bool | None = None
    is_technical_event: bool | None = None
    is_sports_event: bool | None = None
    is_exam_day: bool | None = None
    is_placement_day: bool | None = None
    description: str | None = Field(default=None, max_length=500)


class CalendarResponse(BaseModel):
    calendar_id: int
    calendar_date: date
    day_type: str
    is_working_day: bool
    is_holiday: bool
    holiday_name: str | None = None
    event_type: str | None = None
    event_name: str | None = None
    is_cultural_event: bool
    is_technical_event: bool
    is_sports_event: bool
    is_exam_day: bool
    is_placement_day: bool
    description: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
