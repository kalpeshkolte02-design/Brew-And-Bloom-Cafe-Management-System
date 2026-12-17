"""Customer Reviews and Admin Feedback Management endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.core.security import get_current_user, require_admin
from backend.database.connection import get_db
from backend.models.review import Review
from backend.models.user import User
from backend.schemas.review import ReviewAdminReply, ReviewCreate, ReviewOut

router = APIRouter(prefix="/api/reviews", tags=["Reviews & Feedback"])


def _serialize_review(rev: Review) -> ReviewOut:
    return ReviewOut(
        id=rev.id,
        user_id=rev.user_id,
        customer_name=rev.user.full_name if rev.user else "Guest",
        product_id=rev.product_id,
        product_name=rev.product.name if rev.product else None,
        order_id=rev.order_id,
        rating=rev.rating,
        comment=rev.comment,
        admin_reply=rev.admin_reply,
        is_visible=rev.is_visible,
        created_at=rev.created_at,
    )


@router.get("", response_model=List[ReviewOut])
def list_visible_reviews(
    product_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    q = (
        db.query(Review)
        .options(joinedload(Review.user), joinedload(Review.product))
        .filter(Review.is_visible.is_(True))
    )
    if product_id is not None:
        q = q.filter(Review.product_id == product_id)
    reviews = q.order_by(Review.created_at.desc()).all()
    return [_serialize_review(r) for r in reviews]


@router.post("", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def submit_review(
    payload: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rev = Review(
        user_id=current_user.id,
        product_id=payload.product_id,
        order_id=payload.order_id,
        rating=payload.rating,
        comment=payload.comment.strip(),
        is_visible=True,
    )
    db.add(rev)
    db.commit()
    db.refresh(rev)
    rev = (
        db.query(Review)
        .options(joinedload(Review.user), joinedload(Review.product))
        .filter(Review.id == rev.id)
        .first()
    )
    return _serialize_review(rev)


@router.get("/admin", response_model=List[ReviewOut])
def list_all_reviews_admin(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    reviews = (
        db.query(Review)
        .options(joinedload(Review.user), joinedload(Review.product))
        .order_by(Review.created_at.desc())
        .all()
    )
    return [_serialize_review(r) for r in reviews]


@router.patch("/{review_id}", response_model=ReviewOut)
def reply_or_moderate_review(
    review_id: int,
    payload: ReviewAdminReply,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rev = (
        db.query(Review)
        .options(joinedload(Review.user), joinedload(Review.product))
        .filter(Review.id == review_id)
        .first()
    )
    if not rev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")

    if payload.admin_reply is not None:
        rev.admin_reply = payload.admin_reply.strip()
    if payload.is_visible is not None:
        rev.is_visible = payload.is_visible

    db.commit()
    db.refresh(rev)
    return _serialize_review(rev)
