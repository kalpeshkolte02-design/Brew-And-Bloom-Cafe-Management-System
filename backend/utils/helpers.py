"""Common formatting and slug generation helpers."""
import re
import uuid
from datetime import datetime


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", text.strip().lower())
    return re.sub(r"[-\s]+", "-", cleaned).strip("-")


def generate_order_number() -> str:
    stamp = datetime.utcnow().strftime("%y%m%d")
    suffix = uuid.uuid4().hex[:5].upper()
    return f"BB-{stamp}-{suffix}"


def generate_reservation_code() -> str:
    stamp = datetime.utcnow().strftime("%y%m%d")
    suffix = uuid.uuid4().hex[:4].upper()
    return f"RES-{stamp}-{suffix}"
