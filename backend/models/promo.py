"""Promotional Offer ORM model."""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Enum, Integer, Numeric, String

from backend.database.connection import Base


class Promo(Base):
    __tablename__ = "promos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(40), nullable=False, unique=True, index=True)
    description = Column(String(255), nullable=True)
    discount_type = Column(Enum("percentage", "fixed", name="discount_type_enum"), nullable=False, default="percentage")
    discount_value = Column(Numeric(10, 2), nullable=False)
    min_order_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    max_uses = Column(Integer, nullable=False, default=100)
    times_used = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
