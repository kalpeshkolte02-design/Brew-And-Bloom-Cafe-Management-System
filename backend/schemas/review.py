"""Review and Feedback Pydantic schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    product_id: Optional[int] = None
    order_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=3, max_length=1000)


class ReviewAdminReply(BaseModel):
    admin_reply: Optional[str] = Field(default=None, max_length=1000)
    is_visible: Optional[bool] = None


class ReviewOut(BaseModel):
    id: int
    user_id: int
    customer_name: Optional[str] = None
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    order_id: Optional[int] = None
    rating: int
    comment: str
    admin_reply: Optional[str] = None
    is_visible: bool
    created_at: datetime

    model_config = {"from_attributes": True}
