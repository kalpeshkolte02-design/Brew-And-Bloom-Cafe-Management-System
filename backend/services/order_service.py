"""Order processing, server-side pricing, promo validation, and status transitions."""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.models.order import Order, OrderItem
from backend.models.product import Product
from backend.models.promo import Promo
from backend.models.user import User
from backend.schemas.order import OrderCreate
from backend.services.inventory_service import validate_and_deduct_inventory
from backend.services.notification_service import create_and_push_notification
from backend.utils.helpers import generate_order_number
from backend.websocket.manager import ws_manager

VALID_ORDER_TRANSITIONS: Dict[str, List[str]] = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["preparing", "cancelled"],
    "preparing": ["ready", "cancelled"],
    "ready": ["completed"],
    "completed": [],
    "cancelled": [],
}


def _round_money(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def validate_promo_code(db: Session, code: str, subtotal: Decimal) -> Tuple[Optional[Promo], Decimal, str]:
    clean_code = code.strip().upper()
    promo = db.query(Promo).filter(Promo.code == clean_code).first()
    if not promo:
        return None, Decimal("0.00"), "Promo code not found."
    if not promo.is_active:
        return None, Decimal("0.00"), "Promo code is currently inactive."
    if promo.expires_at and promo.expires_at < datetime.utcnow():
        return None, Decimal("0.00"), "Promo code has expired."
    if promo.times_used >= promo.max_uses:
        return None, Decimal("0.00"), "Promo code usage limit reached."
    if subtotal < Decimal(str(promo.min_order_amount)):
        return None, Decimal("0.00"), f"Minimum order of ₹{promo.min_order_amount} required for {clean_code}."

    if promo.discount_type == "percentage":
        discount = _round_money(subtotal * (Decimal(str(promo.discount_value)) / Decimal("100")))
    else:
        discount = _round_money(min(Decimal(str(promo.discount_value)), subtotal))
    return promo, discount, f"Promo '{clean_code}' applied (-₹{discount})."


async def create_order_transaction(db: Session, user: User, payload: OrderCreate) -> Order:
    """Create an order with server-side prices, promo validation, inventory deduction, and WebSocket broadcast."""
    if payload.order_type == "dine_in" and not payload.table_number:
        payload.table_number = "Counter / Walk-in"

    order_items_spec: List[Tuple[Product, int]] = []
    line_records: List[Tuple[Product, int, Decimal, Decimal, Optional[str]]] = []
    subtotal = Decimal("0.00")
    max_prep = 5

    for item in payload.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product ID {item.product_id} not found.")
        if not product.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"'{product.name}' is currently unavailable.",
            )
        unit_price = Decimal(str(product.price))
        line_total = _round_money(unit_price * Decimal(item.quantity))
        subtotal += line_total
        max_prep = max(max_prep, product.prep_time_minutes)
        order_items_spec.append((product, item.quantity))
        line_records.append((product, item.quantity, unit_price, line_total, item.notes))

    # Validate & deduct inventory inside transaction
    low_stock_alerts = validate_and_deduct_inventory(db, order_items_spec)

    # Promo validation
    discount_amount = Decimal("0.00")
    applied_promo_code = None
    if payload.promo_code:
        promo, discount_amount, msg = validate_promo_code(db, payload.promo_code, subtotal)
        if not promo:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)
        promo.times_used += 1
        applied_promo_code = promo.code

    taxable = max(Decimal("0.00"), subtotal - discount_amount)
    tax_amount = _round_money(taxable * Decimal(str(settings.TAX_RATE)))
    total_amount = _round_money(taxable + tax_amount)

    order = Order(
        order_number=generate_order_number(),
        user_id=user.id,
        order_type=payload.order_type,
        table_number=payload.table_number,
        status="pending",
        subtotal=subtotal,
        discount_amount=discount_amount,
        tax_amount=tax_amount,
        total_amount=total_amount,
        promo_code=applied_promo_code,
        payment_method=payload.payment_method,
        payment_status="paid" if payload.payment_method in ("card", "upi") else "pending",
        special_instructions=payload.special_instructions,
        estimated_prep_minutes=max_prep + 3,
    )
    db.add(order)
    db.flush()

    for product, qty, unit_price, line_total, notes in line_records:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=qty,
                unit_price=unit_price,
                line_total=line_total,
                notes=notes,
            )
        )

    db.commit()
    db.refresh(order)

    # Push real-time new_order event to Admins
    await ws_manager.broadcast_to_admins(
        "new_order",
        {
            "order_id": order.id,
            "order_number": order.order_number,
            "customer_name": user.full_name,
            "order_type": order.order_type,
            "total_amount": float(order.total_amount),
            "status": order.status,
        },
    )
    await create_and_push_notification(
        db,
        title=f"New Order {order.order_number}",
        message=f"{user.full_name} placed a {order.order_type.replace('_', ' ')} order for ₹{order.total_amount}.",
        target_role="admin",
        notification_type="order",
        reference_id=order.order_number,
    )

    # Push low-stock inventory alerts if triggered
    for ing in low_stock_alerts:
        await ws_manager.broadcast_to_admins(
            "inventory_alert",
            {
                "ingredient_id": ing.id,
                "name": ing.name,
                "current_stock": float(ing.current_stock),
                "reorder_level": float(ing.reorder_level),
                "unit": ing.unit,
            },
        )
        await create_and_push_notification(
            db,
            title=f"Low Stock Alert: {ing.name}",
            message=f"Remaining stock is {ing.current_stock} {ing.unit} (reorder threshold: {ing.reorder_level} {ing.unit}).",
            target_role="admin",
            notification_type="inventory",
            reference_id=str(ing.id),
        )

    return order


async def transition_order_status(db: Session, order: Order, new_status: str) -> Order:
    """Validate status transition, persist to DB, and notify customer + admins in real time."""
    if new_status == order.status:
        return order

    allowed = VALID_ORDER_TRANSITIONS.get(order.status, [])
    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition from '{order.status}' to '{new_status}'. Allowed: {allowed}",
        )

    order.status = new_status
    if new_status == "completed":
        order.payment_status = "paid"
    db.commit()
    db.refresh(order)

    event_payload = {
        "order_id": order.id,
        "order_number": order.order_number,
        "status": order.status,
        "estimated_prep_minutes": order.estimated_prep_minutes,
    }
    await ws_manager.send_to_customer(order.user_id, "order_status_updated", event_payload)
    await ws_manager.broadcast_to_admins("order_status_updated", event_payload)

    await create_and_push_notification(
        db,
        title=f"Order {order.order_number} is {order.status.title()}",
        message=f"Your Brew & Bloom order {order.order_number} status updated to '{order.status}'.",
        target_role="customer",
        user_id=order.user_id,
        notification_type="order_status",
        reference_id=order.order_number,
    )
    return order
