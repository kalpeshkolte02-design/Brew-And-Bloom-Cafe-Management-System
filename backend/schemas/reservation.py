"""Table Reservation Pydantic schemas."""
from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ReservationCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    customer_phone: Optional[str] = Field(default=None, max_length=30)
    reservation_date: date
    time_slot: str = Field(..., min_length=3, max_length=20)
    party_size: int = Field(..., ge=1, le=12)
    seating_preference: str = Field(default="Indoor Window", max_length=60)
    special_requests: Optional[str] = Field(default=None, max_length=500)


class ReservationAdminUpdate(BaseModel):
    status: Optional[Literal["pending", "confirmed", "seated", "completed", "cancelled"]] = None
    table_number: Optional[str] = Field(default=None, max_length=20)


class ReservationOut(BaseModel):
    id: int
    reservation_code: str
    user_id: int
    customer_name: str
    customer_phone: Optional[str] = None
    reservation_date: date
    time_slot: str
    party_size: int
    table_number: Optional[str] = None
    seating_preference: str
    status: str
    special_requests: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
