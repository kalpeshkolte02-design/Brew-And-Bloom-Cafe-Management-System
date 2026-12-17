"""WebSocket endpoint for real-time two-way communication."""
from typing import Optional
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from backend.core.logging_config import logger
from backend.core.security import decode_access_token
from backend.websocket.manager import ws_manager

router = APIRouter(tags=["WebSockets"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: Optional[str] = Query(default=None)):
    role = "guest"
    user_id: Optional[int] = None

    if token:
        payload = decode_access_token(token)
        if payload and "sub" in payload:
            try:
                user_id = int(payload["sub"])
                role = payload.get("role", "customer")
            except (TypeError, ValueError):
                role = "guest"
                user_id = None

    await ws_manager.connect(websocket, role=role, user_id=user_id)
    try:
        await websocket.send_json({"event": "connected", "data": {"role": role, "user_id": user_id}})
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"event": "pong", "data": {}})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, role=role, user_id=user_id)
        logger.info("WebSocket disconnected (role=%s, user_id=%s)", role, user_id)
    except Exception as exc:
        ws_manager.disconnect(websocket, role=role, user_id=user_id)
        logger.warning("WebSocket closed with error: %s", str(exc))
