"""REST API client for communicating with the Brew & Bloom FastAPI backend."""
from typing import Any, Dict, Optional, Tuple
import requests

from frontend.config import API_BASE_URL


class ApiClient:
    def __init__(self, base_url: str = API_BASE_URL, token: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def request(
        self,
        method: str,
        path: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 10,
    ) -> Tuple[bool, Any]:
        url = f"{self.base_url}{path}"
        try:
            resp = requests.request(
                method=method,
                url=url,
                headers=self._headers(),
                json=json_data,
                params=params,
                timeout=timeout,
            )
            if resp.status_code in (200, 201):
                if "text/csv" in resp.headers.get("Content-Type", ""):
                    return True, resp.text
                return True, resp.json()
            try:
                detail = resp.json().get("detail", resp.text)
            except Exception:
                detail = resp.text or f"HTTP {resp.status_code}"
            return False, detail
        except requests.exceptions.ConnectionError:
            return False, (
                f"Cannot reach FastAPI backend at {self.base_url}. "
                "Make sure the backend server is running."
            )
        except requests.exceptions.Timeout:
            return False, "Request timed out while waiting for the backend."
        except Exception as exc:
            return False, str(exc)

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Tuple[bool, Any]:
        return self.request("GET", path, params=params)

    def post(self, path: str, json_data: Optional[Dict[str, Any]] = None) -> Tuple[bool, Any]:
        return self.request("POST", path, json_data=json_data)

    def put(self, path: str, json_data: Optional[Dict[str, Any]] = None) -> Tuple[bool, Any]:
        return self.request("PUT", path, json_data=json_data)

    def patch(self, path: str, json_data: Optional[Dict[str, Any]] = None) -> Tuple[bool, Any]:
        return self.request("PATCH", path, json_data=json_data)

    def delete(self, path: str) -> Tuple[bool, Any]:
        return self.request("DELETE", path)

    def health(self) -> Tuple[bool, Dict[str, Any]]:
        ok, data = self.get("/api/health")
        if ok and isinstance(data, dict):
            return True, data
        return False, {"status": "offline", "database": "unknown", "message": str(data)}
