"""Ingredient inventory schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class IngredientCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    unit: str = Field(..., min_length=1, max_length=30)
    current_stock: float = Field(default=0.0, ge=0)
    reorder_level: float = Field(default=10.0, ge=0)
    cost_per_unit: float = Field(default=0.0, ge=0)
    supplier_name: Optional[str] = Field(default=None, max_length=140)


class IngredientUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    unit: Optional[str] = Field(default=None, min_length=1, max_length=30)
    current_stock: Optional[float] = Field(default=None, ge=0)
    reorder_level: Optional[float] = Field(default=None, ge=0)
    cost_per_unit: Optional[float] = Field(default=None, ge=0)
    supplier_name: Optional[str] = Field(default=None, max_length=140)


class RestockRequest(BaseModel):
    quantity_added: float = Field(..., gt=0)


class IngredientOut(BaseModel):
    id: int
    name: str
    unit: str
    current_stock: float
    reorder_level: float
    cost_per_unit: float
    supplier_name: Optional[str] = None
    is_low_stock: bool = False
    last_restocked_at: Optional[datetime] = None
    updated_at: datetime

    model_config = {"from_attributes": True}
