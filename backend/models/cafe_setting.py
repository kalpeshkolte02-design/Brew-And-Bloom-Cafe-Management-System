"""Cafe operational settings ORM model."""
from datetime import datetime
from sqlalchemy import Column, DateTime, String

from backend.database.connection import Base


class CafeSetting(Base):
    __tablename__ = "cafe_settings"

    setting_key = Column(String(80), primary_key=True)
    setting_value = Column(String(500), nullable=False)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
