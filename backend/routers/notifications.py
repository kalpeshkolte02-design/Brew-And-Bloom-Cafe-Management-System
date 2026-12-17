"""Real-time and persistent notifications endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.security import get_current_user
from backend.database.connection import get_db
from backend.models.notification import Notification
from backend.models.user import User
from backend.schemas.notification import NotificationOut

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=List[NotificationOut])
def list_my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Notification)
    if current_user.role == "admin":
        q = q.filter(Notification.target_role.in_(["admin", "all"]))
    else:
        q = q.filter(
            ((Notification.target_role == "customer") & (Notification.user_id == current_user.id))
            | (Notification.target_role == "all")
        )
    return q.order_by(Notification.created_at.desc()).limit(50).all()


@router.patch("/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    if current_user.role != "admin" and notif.user_id not in (None, current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    notif.is_read = True
    db.commit()
    return {"id": notif.id, "is_read": True}


@router.post("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role == "admin":
        db.query(Notification).filter(Notification.target_role.in_(["admin", "all"])).update({"is_read": True})
    else:
        db.query(Notification).filter(Notification.user_id == current_user.id).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read."}
