"""Frontend configuration, paths, and Brew & Bloom design tokens."""
import os
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
STYLES_PATH = os.path.join(os.path.dirname(__file__), "styles", "theme.css")

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
WS_BASE_URL = os.getenv("WS_BASE_URL", "ws://127.0.0.1:8000").rstrip("/")

PALETTE = {
    "espresso": "#4A2C2A",
    "dark_brown": "#2C1810",
    "cream": "#FAF6F0",
    "beige": "#EFE6D8",
    "white": "#FFFFFF",
    "sage": "#4F7942",
    "caramel": "#C48A52",
}


def resolve_asset_path(rel_path: str | None) -> str:
    """Resolve a stored relative asset path to an absolute local path with a safe fallback."""
    if rel_path:
        candidate = os.path.join(ROOT_DIR, rel_path.replace("/", os.sep))
        if os.path.exists(candidate):
            return candidate
    return os.path.join(ASSETS_DIR, "images", "espresso.png")
