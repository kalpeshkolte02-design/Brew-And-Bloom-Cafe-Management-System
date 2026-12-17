"""Real-time two-way WebSocket connection manager."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from fastapi import WebSocket

from backend.core.logging_config import logger


class ConnectionManager:
    """Manages active WebSocket connections for admins, customers, and public menu watchers."""

    def __init__(self) -> None:
        self.admin_connections: List[WebSocket] = []
        self.customer_connections: Dict[int, List[WebSocket]] = {}
        self.guest_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket, role: str = "guest", user_id: Optional[int] = None) -> None:
        await websocket.accept()
        if role == "admin":
            self.admin_connections.append(websocket)
            logger.info("WebSocket connected: admin (total admins=%d)", len(self.admin_connections))
        elif role == "customer" and user_id is not None:
            self.customer_connections.setdefault(user_id, []).append(websocket)
            logger.info("WebSocket connected: customer_id=%d", user_id)
        else:
            self.guest_connections.append(websocket)
            logger.info("WebSocket connected: guest (total guests=%d)", len(self.guest_connections))

    def disconnect(self, websocket: WebSocket, role: str = "guest", user_id: Optional[int] = None) -> None:
        if role == "admin" and websocket in self.admin_connections:
            self.admin_connections.remove(websocket)
        elif role == "customer" and user_id is not None:
            conns = self.customer_connections.get(user_id, [])
            if websocket in conns:
                conns.remove(websocket)
            if not conns and user_id in self.customer_connections:
                del self.customer_connections[user_id]
        elif websocket in self.guest_connections:
            self.guest_connections.remove(websocket)

    @staticmethod
    def _build_payload(event_type: str, data: Any) -> Dict[str, Any]:
        return {
            "event": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

    async def _safe_send(self, websocket: WebSocket, payload: Dict[str, Any]) -> bool:
        try:
            await websocket.send_json(payload)
            return True
        except Exception:
            return False

    async def broadcast_to_admins(self, event_type: str, data: Any) -> None:
        payload = self._build_payload(event_type, data)
        dead: List[WebSocket] = []
        for ws in list(self.admin_connections):
            if not await self._safe_send(ws, payload):
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, role="admin")

    async def send_to_customer(self, user_id: int, event_type: str, data: Any) -> None:
        payload = self._build_payload(event_type, data)
        conns = list(self.customer_connections.get(user_id, []))
        dead: List[WebSocket] = []
        for ws in conns:
            if not await self._safe_send(ws, payload):
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, role="customer", user_id=user_id)

    async def broadcast_all(self, event_type: str, data: Any) -> None:
        payload = self._build_payload(event_type, data)
        for ws in list(self.admin_connections):
            if not await self._safe_send(ws, payload):
                self.disconnect(ws, role="admin")
        for uid, conns in list(self.customer_connections.items()):
            for ws in list(conns):
                if not await self._safe_send(ws, payload):
                    self.disconnect(ws, role="customer", user_id=uid)
        for ws in list(self.guest_connections):
            if not await self._safe_send(ws, payload):
                self.disconnect(ws, role="guest")


ws_manager = ConnectionManager()
