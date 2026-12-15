from sqlalchemy import TIMESTAMP, BigInteger, Column, Date, Numeric, String, Text, text

from app.database.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    expense_id = Column(BigInteger, primary_key=True, autoincrement=True)
    expense_name = Column(String(150), nullable=False)
    expense_category = Column(String(50), nullable=True)
    amount = Column(Numeric(10, 2), nullable=False)
    expense_date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
