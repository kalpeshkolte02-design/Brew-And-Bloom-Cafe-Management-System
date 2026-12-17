"""Table Reservation ORM model."""
from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.database.connection import Base


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    reservation_code = Column(String(32), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    customer_name = Column(String(120), nullable=False)
    customer_phone = Column(String(30), nullable=True)
    reservation_date = Column(Date, nullable=False, index=True)
    time_slot = Column(String(20), nullable=False)
    party_size = Column(Integer, nullable=False)
    table_number = Column(String(20), nullable=True)
    seating_preference = Column(String(60), nullable=False, default="Indoor Window")
    status = Column(
        Enum("pending", "confirmed", "seated", "completed", "cancelled", name="reservation_status_enum"),
        nullable=False,
        default="pending",
    )
    special_requests = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="reservations")
