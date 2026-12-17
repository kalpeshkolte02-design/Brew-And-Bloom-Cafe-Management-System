"""Order and Checkout Pydantic schemas."""
from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1, le=50)
    notes: Optional[str] = Field(default=None, max_length=255)


class OrderCreate(BaseModel):
    order_type: Literal["dine_in", "takeaway", "delivery"] = "dine_in"
    table_number: Optional[str] = Field(default=None, max_length=20)
    promo_code: Optional[str] = Field(default=None, max_length=40)
    payment_method: Literal["card", "upi", "cash"] = "card"
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    items: List[OrderItemCreate] = Field(..., min_length=1)


class OrderStatusUpdate(BaseModel):
    status: Literal["pending", "confirmed", "preparing", "ready", "completed", "cancelled"]


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    line_total: float
    notes: Optional[str] = None

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    order_number: str
    user_id: int
    customer_name: Optional[str] = None
    order_type: str
    table_number: Optional[str] = None
    status: str
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    promo_code: Optional[str] = None
    payment_method: str
    payment_status: str
    special_instructions: Optional[str] = None
    estimated_prep_minutes: int
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}
