"""Promotional Offers endpoints."""
from decimal import Decimal
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.security import require_admin
from backend.database.connection import get_db
from backend.models.promo import Promo
from backend.models.user import User
from backend.schemas.promo import PromoCreate, PromoOut, PromoUpdate, PromoValidateResponse
from backend.services.order_service import validate_promo_code

router = APIRouter(prefix="/api/promos", tags=["Promotional Offers"])


@router.get("/active", response_model=List[PromoOut])
def list_active_promos(db: Session = Depends(get_db)):
    return db.query(Promo).filter(Promo.is_active.is_(True)).order_by(Promo.created_at.desc()).all()


@router.get("/validate", response_model=PromoValidateResponse)
def validate_promo(
    code: str = Query(..., min_length=2),
    subtotal: float = Query(..., ge=0),
    db: Session = Depends(get_db),
):
    promo, discount, msg = validate_promo_code(db, code, Decimal(str(subtotal)))
    return PromoValidateResponse(
        valid=promo is not None,
        code=code.strip().upper(),
        discount_amount=float(discount),
        message=msg,
    )


@router.get("", response_model=List[PromoOut])
def list_all_promos_admin(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Promo).order_by(Promo.created_at.desc()).all()


@router.post("", response_model=PromoOut, status_code=status.HTTP_201_CREATED)
def create_promo(
    payload: PromoCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    clean_code = payload.code.strip().upper()
    if db.query(Promo).filter(Promo.code == clean_code).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Promo code already exists.")

    promo = Promo(
        code=clean_code,
        description=payload.description,
        discount_type=payload.discount_type,
        discount_value=payload.discount_value,
        min_order_amount=payload.min_order_amount,
        max_uses=payload.max_uses,
        is_active=payload.is_active,
        expires_at=payload.expires_at,
    )
    db.add(promo)
    db.commit()
    db.refresh(promo)
    return promo


@router.put("/{promo_id}", response_model=PromoOut)
def update_promo(
    promo_id: int,
    payload: PromoUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    promo = db.query(Promo).filter(Promo.id == promo_id).first()
    if not promo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Promo not found.")

    for field in [
        "description",
        "discount_type",
        "discount_value",
        "min_order_amount",
        "max_uses",
        "is_active",
        "expires_at",
    ]:
        val = getattr(payload, field)
        if val is not None:
            setattr(promo, field, val)

    db.commit()
    db.refresh(promo)
    return promo


@router.delete("/{promo_id}")
def delete_promo(
    promo_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    promo = db.query(Promo).filter(Promo.id == promo_id).first()
    if not promo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Promo not found.")
    db.delete(promo)
    db.commit()
    return {"message": f"Promo '{promo.code}' deleted."}
