"""Customer and Admin Order Management endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.core.security import get_current_user, require_admin
from backend.database.connection import get_db
from backend.models.order import Order
from backend.models.user import User
from backend.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate
from backend.services.order_service import create_order_transaction, transition_order_status

router = APIRouter(prefix="/api/orders", tags=["Orders"])


def _serialize_order(order: Order) -> OrderOut:
    return OrderOut(
        id=order.id,
        order_number=order.order_number,
        user_id=order.user_id,
        customer_name=order.user.full_name if order.user else None,
        order_type=order.order_type,
        table_number=order.table_number,
        status=order.status,
        subtotal=float(order.subtotal),
        discount_amount=float(order.discount_amount),
        tax_amount=float(order.tax_amount),
        total_amount=float(order.total_amount),
        promo_code=order.promo_code,
        payment_method=order.payment_method,
        payment_status=order.payment_status,
        special_instructions=order.special_instructions,
        estimated_prep_minutes=order.estimated_prep_minutes,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=order.items,
    )


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def place_order(
    payload: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = await create_order_transaction(db, current_user, payload)
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .filter(Order.id == order.id)
        .first()
    )
    return _serialize_order(order)


@router.get("/my", response_model=List[OrderOut])
def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    orders = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return [_serialize_order(o) for o in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    if current_user.role != "admin" and order.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this order.")
    return _serialize_order(order)


@router.get("", response_model=List[OrderOut])
def list_all_orders_admin(
    status_filter: Optional[str] = None,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(Order).options(joinedload(Order.items), joinedload(Order.user))
    if status_filter and status_filter != "all":
        q = q.filter(Order.status == status_filter)
    orders = q.order_by(Order.created_at.desc()).all()
    return [_serialize_order(o) for o in orders]


@router.patch("/{order_id}/status", response_model=OrderOut)
async def update_order_status_admin(
    order_id: int,
    payload: OrderStatusUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    updated = await transition_order_status(db, order, payload.status)
    return _serialize_order(updated)
