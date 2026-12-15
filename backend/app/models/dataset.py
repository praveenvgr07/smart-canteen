from sqlalchemy import JSON, Column, Date, Integer, String

from app.database.database import Base


class DatasetRecord(Base):
    __tablename__ = "dataset_records"

    record_id = Column(String(20), primary_key=True)
    date = Column(Date, nullable=False, index=True)
    day_of_week = Column(String(20), nullable=False)
    food_id = Column(String(10), nullable=False, index=True)
    meal_slot = Column(String(30), nullable=False, index=True)
    true_demand = Column(Integer, nullable=False)
    customer_count = Column(Integer, nullable=False)
    actual_student_attendance = Column(Integer, nullable=False)
    payload = Column(JSON, nullable=False)
