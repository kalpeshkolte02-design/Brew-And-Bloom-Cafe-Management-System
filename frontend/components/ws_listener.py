"""Real-time WebSocket background listener for Streamlit sessions."""
import json
import queue
import threading
import time
from typing import Any, Dict, List, Optional
import streamlit as st
import websocket

from frontend.config import WS_BASE_URL


class WebSocketClientWorker:
    """Background thread maintaining a persistent WebSocket connection to FastAPI."""

    def __init__(self, ws_url: str, token: Optional[str] = None) -> None:
        self.ws_url = ws_url
        self.token = token
        self.events: queue.Queue = queue.Queue()
        self.connected: bool = False
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._ws_app: Optional[websocket.WebSocketApp] = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._ws_app:
            try:
                self._ws_app.close()
            except Exception:
                pass

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            url = f"{self.ws_url}/ws"
            if self.token:
                url = f"{url}?token={self.token}"

            def on_open(_ws):
                self.connected = True

            def on_message(_ws, message: str):
                try:
                    data = json.loads(message)
                    self.events.put(data)
                except Exception:
                    pass

            def on_close(_ws, _code, _msg):
                self.connected = False

            def on_error(_ws, _err):
                self.connected = False

            self._ws_app = websocket.WebSocketApp(
                url,
                on_open=on_open,
                on_message=on_message,
                on_close=on_close,
                on_error=on_error,
            )
            try:
                self._ws_app.run_forever(ping_interval=20, ping_timeout=10)
            except Exception:
                self.connected = False

            if not self._stop_event.is_set():
                time.sleep(3)


def ensure_ws_worker(token: Optional[str]) -> WebSocketClientWorker:
    """Ensure a WebSocket worker is active for the current session token."""
    worker: Optional[WebSocketClientWorker] = st.session_state.get("_ws_worker")
    current_token = st.session_state.get("_ws_token")

    if worker is None or current_token != token:
        if worker is not None:
            worker.stop()
        worker = WebSocketClientWorker(WS_BASE_URL, token=token)
        worker.start()
        st.session_state["_ws_worker"] = worker
        st.session_state["_ws_token"] = token
    return worker


def drain_ws_events() -> List[Dict[str, Any]]:
    """Drain all pending WebSocket events from the background queue."""
    worker: Optional[WebSocketClientWorker] = st.session_state.get("_ws_worker")
    if not worker:
        return []
    collected: List[Dict[str, Any]] = []
    while not worker.events.empty():
        try:
            ev = worker.events.get_nowait()
            if ev.get("event") not in ("connected", "pong"):
                collected.append(ev)
        except queue.Empty:
            break
    return collected
