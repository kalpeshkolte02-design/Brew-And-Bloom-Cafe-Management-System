"""Ingredient inventory ORM model."""
from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, Numeric, String
from sqlalchemy.orm import relationship

from backend.database.connection import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(120), nullable=False, unique=True)
    unit = Column(String(30), nullable=False)
    current_stock = Column(Numeric(10, 2), nullable=False, default=0.00)
    reorder_level = Column(Numeric(10, 2), nullable=False, default=10.00)
    cost_per_unit = Column(Numeric(10, 2), nullable=False, default=0.00)
    supplier_name = Column(String(140), nullable=True)
    last_restocked_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    product_links = relationship("ProductIngredient", back_populates="ingredient")
