"""Table Reservation endpoints for Customers and Admins."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.security import get_current_user, require_admin
from backend.database.connection import get_db
from backend.models.reservation import Reservation
from backend.models.user import User
from backend.schemas.reservation import ReservationAdminUpdate, ReservationCreate, ReservationOut
from backend.services.reservation_service import create_reservation_safe, update_reservation_admin

router = APIRouter(prefix="/api/reservations", tags=["Reservations"])


@router.post("", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    payload: ReservationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await create_reservation_safe(db, current_user, payload)


@router.get("/my", response_model=List[ReservationOut])
def get_my_reservations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Reservation)
        .filter(Reservation.user_id == current_user.id)
        .order_by(Reservation.reservation_date.desc(), Reservation.created_at.desc())
        .all()
    )


@router.post("/{reservation_id}/cancel", response_model=ReservationOut)
async def cancel_my_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reservation not found.")
    if current_user.role != "admin" and res.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    if res.status in ("completed", "cancelled"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Reservation is already {res.status}.")
    return await update_reservation_admin(db, res, ReservationAdminUpdate(status="cancelled"))


@router.get("", response_model=List[ReservationOut])
def list_all_reservations_admin(
    status_filter: Optional[str] = None,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(Reservation)
    if status_filter and status_filter != "all":
        q = q.filter(Reservation.status == status_filter)
    return q.order_by(Reservation.reservation_date.asc(), Reservation.time_slot.asc()).all()


@router.patch("/{reservation_id}", response_model=ReservationOut)
async def update_reservation_by_admin(
    reservation_id: int,
    payload: ReservationAdminUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reservation not found.")
    return await update_reservation_admin(db, res, payload)
