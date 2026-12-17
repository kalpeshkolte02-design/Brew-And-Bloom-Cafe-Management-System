"""Admin Customer Management endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.security import require_admin
from backend.database.connection import get_db
from backend.models.order import Order
from backend.models.user import User
from backend.schemas.auth import CustomerAdminSummary

router = APIRouter(prefix="/api/customers", tags=["Customer Management"])


@router.get("", response_model=List[CustomerAdminSummary])
def list_customers(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    customers = db.query(User).filter(User.role == "customer").order_by(User.created_at.desc()).all()
    results: List[CustomerAdminSummary] = []
    for c in customers:
        orders = db.query(Order).filter(Order.user_id == c.id, Order.status != "cancelled").all()
        results.append(
            CustomerAdminSummary(
                id=c.id,
                full_name=c.full_name,
                email=c.email,
                phone=c.phone,
                is_active=c.is_active,
                preferences=c.preferences,
                created_at=c.created_at,
                order_count=len(orders),
                total_spend=round(sum(float(o.total_amount) for o in orders), 2),
            )
        )
    return results


@router.patch("/{customer_id}/toggle-active")
def toggle_customer_active(
    customer_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == customer_id, User.role == "customer").first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    user.is_active = not user.is_active
    db.commit()
    return {"id": user.id, "is_active": user.is_active}
