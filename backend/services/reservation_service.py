"""Table reservation conflict detection and status workflow."""
from datetime import date
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.models.reservation import Reservation
from backend.models.user import User
from backend.schemas.reservation import ReservationAdminUpdate, ReservationCreate
from backend.services.notification_service import create_and_push_notification
from backend.utils.helpers import generate_reservation_code
from backend.websocket.manager import ws_manager

ACTIVE_RESERVATION_STATUSES = ("pending", "confirmed", "seated")


async def create_reservation_safe(db: Session, user: User, payload: ReservationCreate) -> Reservation:
    if payload.reservation_date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reservation date cannot be in the past.",
        )

    # Conflict check 1: Prevent same customer double-booking the exact same slot
    duplicate = (
        db.query(Reservation)
        .filter(
            Reservation.user_id == user.id,
            Reservation.reservation_date == payload.reservation_date,
            Reservation.time_slot == payload.time_slot,
            Reservation.status.in_(ACTIVE_RESERVATION_STATUSES),
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"You already have an active reservation ({duplicate.reservation_code}) for {payload.reservation_date} at {payload.time_slot}.",
        )

    # Conflict check 2: Cafe table capacity check
    active_count = (
        db.query(Reservation)
        .filter(
            Reservation.reservation_date == payload.reservation_date,
            Reservation.time_slot == payload.time_slot,
            Reservation.status.in_(ACTIVE_RESERVATION_STATUSES),
        )
        .count()
    )
    if active_count >= settings.MAX_TABLES:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"All {settings.MAX_TABLES} tables are booked for {payload.reservation_date} at {payload.time_slot}. Please pick another time slot.",
        )

    res = Reservation(
        reservation_code=generate_reservation_code(),
        user_id=user.id,
        customer_name=payload.customer_name,
        customer_phone=payload.customer_phone or user.phone,
        reservation_date=payload.reservation_date,
        time_slot=payload.time_slot,
        party_size=payload.party_size,
        seating_preference=payload.seating_preference,
        special_requests=payload.special_requests,
        status="pending",
    )
    db.add(res)
    db.commit()
    db.refresh(res)

    ws_data = {
        "id": res.id,
        "reservation_code": res.reservation_code,
        "customer_name": res.customer_name,
        "reservation_date": str(res.reservation_date),
        "time_slot": res.time_slot,
        "party_size": res.party_size,
        "status": res.status,
    }
    await ws_manager.broadcast_to_admins("reservation_created", ws_data)
    await create_and_push_notification(
        db,
        title=f"New Table Request {res.reservation_code}",
        message=f"{res.customer_name} requested a table for {res.party_size} on {res.reservation_date} at {res.time_slot}.",
        target_role="admin",
        notification_type="reservation",
        reference_id=res.reservation_code,
    )
    return res


async def update_reservation_admin(db: Session, res: Reservation, payload: ReservationAdminUpdate) -> Reservation:
    if payload.table_number is not None:
        # Check table conflict on same date & time_slot
        conflict = (
            db.query(Reservation)
            .filter(
                Reservation.id != res.id,
                Reservation.reservation_date == res.reservation_date,
                Reservation.time_slot == res.time_slot,
                Reservation.table_number == payload.table_number,
                Reservation.status.in_(ACTIVE_RESERVATION_STATUSES),
            )
            .first()
        )
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Table {payload.table_number} is already assigned to {conflict.reservation_code} at {res.time_slot}.",
            )
        res.table_number = payload.table_number

    if payload.status is not None:
        res.status = payload.status

    db.commit()
    db.refresh(res)

    ws_data = {
        "id": res.id,
        "reservation_code": res.reservation_code,
        "status": res.status,
        "table_number": res.table_number,
    }
    await ws_manager.send_to_customer(res.user_id, "reservation_updated", ws_data)
    await ws_manager.broadcast_to_admins("reservation_updated", ws_data)

    await create_and_push_notification(
        db,
        title=f"Reservation {res.reservation_code} {res.status.title()}",
        message=f"Your reservation for {res.reservation_date} at {res.time_slot} is now '{res.status}'"
        + (f" (Table {res.table_number})." if res.table_number else "."),
        target_role="customer",
        user_id=res.user_id,
        notification_type="reservation",
        reference_id=res.reservation_code,
    )
    return res
