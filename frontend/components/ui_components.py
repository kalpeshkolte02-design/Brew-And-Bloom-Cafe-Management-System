"""Shared UI components, dual Black/White theme CSS, status badges, and health banners."""
import streamlit as st

from frontend.services.api_client import ApiClient


def inject_theme_css(theme_mode: str = "Dark (Espresso Black)") -> None:
    """Inject high-contrast custom CSS for either Black (Dark) or White (Light) cafe theme."""
    is_dark = theme_mode.startswith("Dark")

    if is_dark:
        bg_main = "#120D0A"
        bg_sidebar = "#1A130F"
        bg_card = "#1F1713"
        bg_card_alt = "#281E18"
        border_col = "#3B2D24"
        text_primary = "#FAF6F0"
        text_muted = "#CBBBA9"
        accent_primary = "#D4A373"
        accent_hover = "#5E8B50"
        btn_text = "#120D0A"
        input_bg = "#241B16"
    else:
        bg_main = "#FAF6F0"
        bg_sidebar = "#EFE6D8"
        bg_card = "#FFFFFF"
        bg_card_alt = "#F5EFE6"
        border_col = "#DFD3C3"
        text_primary = "#2C1810"
        text_muted = "#5C4338"
        accent_primary = "#4A2C2A"
        accent_hover = "#4F7942"
        btn_text = "#FFFFFF"
        input_bg = "#FFFFFF"

    css = f"""
    <style>
    /* Hide Streamlit's auto-detected internal pages/ directory nav */
    [data-testid="stSidebarNav"] {{
        display: none !important;
    }}

    /* Root App & Main Canvas */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background-color: {bg_main} !important;
        color: {text_primary} !important;
    }}

    /* Sidebar */
    section[data-testid="stSidebar"], section[data-testid="stSidebar"] > div {{
        background-color: {bg_sidebar} !important;
        border-right: 1px solid {border_col} !important;
        color: {text_primary} !important;
    }}

    /* Force readable typography everywhere (prevents OS dark-mode clash) */
    .stApp p, .stApp span, .stApp label, .stApp li,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-baseweb="radio"] label div,
    [data-baseweb="checkbox"] label div,
    .stCaption, small {{
        color: {text_primary} !important;
    }}

    .stApp small, .stCaption {{
        color: {text_muted} !important;
    }}

    h1, h2, h3, h4, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
        color: {text_primary} !important;
        font-family: 'Georgia', serif !important;
    }}

    /* Inputs, Selectboxes, Textareas */
    input, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {{
        background-color: {input_bg} !important;
        color: {text_primary} !important;
        border-color: {border_col} !important;
    }}

    /* Primary & Secondary Buttons */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {{
        background-color: {accent_primary} !important;
        color: {btn_text} !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }}

    .stButton > button[kind="primary"] *,
    .stFormSubmitButton > button[kind="primary"] * {{
        color: {btn_text} !important;
    }}

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {{
        background-color: {accent_hover} !important;
        color: #FFFFFF !important;
    }}

    .stButton > button {{
        background-color: {bg_card} !important;
        color: {text_primary} !important;
        border: 1px solid {accent_primary} !important;
        border-radius: 10px !important;
    }}

    /* Custom Cafe Cards */
    .bb-card {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 1rem;
        color: {text_primary};
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
    }}

    .bb-story-card {{
        background-color: {bg_card_alt};
        border: 1px solid {border_col};
        border-radius: 12px;
        padding: 1.1rem;
        text-align: center;
        color: {text_primary};
        min-height: 150px;
    }}

    .bb-hero-box {{
        background: linear-gradient(135deg, #1E140F 0%, #3A231A 100%);
        border: 1px solid #4E3427;
        border-radius: 18px;
        padding: 2rem 2.2rem;
        color: #FAF6F0 !important;
        margin-bottom: 1.5rem;
    }}

    .bb-hero-box h1, .bb-hero-box p, .bb-hero-box span {{
        color: #FAF6F0 !important;
    }}

    .bb-kpi-card {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        border-left: 5px solid {accent_hover};
        border-radius: 12px;
        padding: 1rem 1.15rem;
        color: {text_primary};
    }}

    .bb-kpi-label {{
        font-size: 0.8rem;
        color: {text_muted};
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }}

    .bb-kpi-value {{
        font-size: 1.7rem;
        color: {text_primary};
        font-weight: 700;
        margin-top: 0.25rem;
    }}

    /* Badges */
    .bb-badge {{
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }}
    .bb-badge-green {{ background-color: #2E5A27; color: #FFFFFF !important; }}
    .bb-badge-brown {{ background-color: {bg_card_alt}; color: {text_primary} !important; border: 1px solid {border_col}; }}
    .bb-badge-amber {{ background-color: #B4690E; color: #FFFFFF !important; }}
    .bb-badge-red {{ background-color: #9E2A2B; color: #FFFFFF !important; }}

    .bb-live-pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #2E5A27;
        color: #FFFFFF !important;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }}

    /* Expanders & Alerts */
    [data-testid="stExpander"] {{
        background-color: {bg_card} !important;
        border: 1px solid {border_col} !important;
        border-radius: 12px !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_backend_health_banner(api: ApiClient) -> bool:
    """Check backend & MySQL status; display clear setup guide if unconfigured."""
    ok, health = api.health()
    if not ok:
        st.error(
            f"**Backend Server Offline**: {health.get('message', '')}\n\n"
            "Start the backend in a terminal:\n"
            "`uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload`"
        )
        return False

    if health.get("database") != "connected":
        st.warning(
            f"**MySQL Database Setup Required**: {health.get('message', '')}\n\n"
            "1. Copy `.env.example` to `.env` and enter your `DB_PASSWORD`.\n"
            "2. Run `python -m backend.database.init_db` to create tables and seed data.\n"
            "3. Refresh this page."
        )
        return False
    return True


def status_badge(status_val: str) -> str:
    s = status_val.lower()
    if s in ("completed", "ready", "confirmed", "seated", "paid", "available", "active"):
        cls = "bb-badge-green"
    elif s in ("preparing", "pending"):
        cls = "bb-badge-amber"
    elif s in ("cancelled", "refunded", "unavailable", "hidden", "inactive"):
        cls = "bb-badge-red"
    else:
        cls = "bb-badge-brown"
    return f'<span class="bb-badge {cls}">{status_val.replace("_", " ").title()}</span>'


def render_kpi_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f'<div style="font-size:0.8rem;opacity:0.8;margin-top:4px;">{subtext}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="bb-kpi-card">
            <div class="bb-kpi-label">{label}</div>
            <div class="bb-kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_order_stepper(current_status: str) -> None:
    if current_status == "cancelled":
        st.error("This order was cancelled.")
        return

    steps = ["pending", "confirmed", "preparing", "ready", "completed"]
    labels = ["Order Placed", "Confirmed", "Preparing", "Ready for Pickup", "Completed"]
    idx = steps.index(current_status) if current_status in steps else 0

    cols = st.columns(len(steps))
    for i, (col, label) in enumerate(zip(cols, labels)):
        with col:
            if i < idx:
                st.success(f"✓ {label}")
            elif i == idx:
                st.info(f"● {label}")
            else:
                st.caption(f"○ {label}")


def format_inr(amount: float) -> str:
    return f"₹{amount:,.2f}"