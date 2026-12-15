from sqlalchemy import TIMESTAMP, Boolean, Column, Date, Integer, String, Text, text

from app.database.database import Base


class CollegeCalendar(Base):
    __tablename__ = "college_calendar"

    calendar_id = Column(Integer, primary_key=True, autoincrement=True)
    calendar_date = Column(Date, nullable=False, unique=True)
    day_type = Column(String(30), nullable=False)
    is_working_day = Column(Boolean, nullable=True, server_default=text("1"))
    is_holiday = Column(Boolean, nullable=True, server_default=text("0"))
    holiday_name = Column(String(100), nullable=True)
    event_type = Column(String(50), nullable=True)
    event_name = Column(String(150), nullable=True)
    is_cultural_event = Column(Boolean, nullable=True, server_default=text("0"))
    is_technical_event = Column(Boolean, nullable=True, server_default=text("0"))
    is_sports_event = Column(Boolean, nullable=True, server_default=text("0"))
    is_exam_day = Column(Boolean, nullable=True, server_default=text("0"))
    is_placement_day = Column(Boolean, nullable=True, server_default=text("0"))
    description = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
