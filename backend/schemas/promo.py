"""Promotional Offer Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class PromoCreate(BaseModel):
    code: str = Field(..., min_length=3, max_length=40)
    description: Optional[str] = Field(default=None, max_length=255)
    discount_type: Literal["percentage", "fixed"] = "percentage"
    discount_value: float = Field(..., gt=0)
    min_order_amount: float = Field(default=0.0, ge=0)
    max_uses: int = Field(default=100, ge=1)
    is_active: bool = True
    expires_at: Optional[datetime] = None


class PromoUpdate(BaseModel):
    description: Optional[str] = Field(default=None, max_length=255)
    discount_type: Optional[Literal["percentage", "fixed"]] = None
    discount_value: Optional[float] = Field(default=None, gt=0)
    min_order_amount: Optional[float] = Field(default=None, ge=0)
    max_uses: Optional[int] = Field(default=None, ge=1)
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None


class PromoValidateResponse(BaseModel):
    valid: bool
    code: str
    discount_amount: float
    message: str


class PromoOut(BaseModel):
    id: int
    code: str
    description: Optional[str] = None
    discount_type: str
    discount_value: float
    min_order_amount: float
    max_uses: int
    times_used: int
    is_active: bool
    expires_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
