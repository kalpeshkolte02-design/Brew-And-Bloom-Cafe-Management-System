"""Persistent notification creation and real-time WebSocket dispatch."""
from typing import Optional
from sqlalchemy.orm import Session

from backend.models.notification import Notification
from backend.websocket.manager import ws_manager


async def create_and_push_notification(
    db: Session,
    *,
    title: str,
    message: str,
    target_role: str = "customer",
    user_id: Optional[int] = None,
    notification_type: str = "info",
    reference_id: Optional[str] = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        target_role=target_role,
        title=title,
        message=message,
        notification_type=notification_type,
        reference_id=reference_id,
        is_read=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)

    payload = {
        "id": notif.id,
        "title": notif.title,
        "message": notif.message,
        "notification_type": notif.notification_type,
        "reference_id": notif.reference_id,
        "created_at": notif.created_at.isoformat(),
    }

    if target_role == "admin":
        await ws_manager.broadcast_to_admins("notification", payload)
    elif target_role == "customer" and user_id is not None:
        await ws_manager.send_to_customer(user_id, "notification", payload)
    else:
        await ws_manager.broadcast_all("notification", payload)

    return notif
