"""Brew & Bloom - Admin Operations Application (Streamlit, Port 8502)."""
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st

from frontend.components.ui_components import inject_theme_css, render_backend_health_banner
from frontend.components.ws_listener import drain_ws_events, ensure_ws_worker
from frontend.config import resolve_asset_path
from frontend.pages.admin_pages import (
    page_admin_dashboard,
    page_admin_login,
    page_admin_settings,
    page_category_management,
    page_customer_management,
    page_feedback_management,
    page_inventory_management,
    page_menu_management,
    page_order_management,
    page_product_management,
    page_promos_management,
    page_reports,
    page_reservation_management,
    page_sales_analytics,
)
from frontend.services.api_client import ApiClient

st.set_page_config(
    page_title="Brew & Bloom — Admin Portal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "ui_theme" not in st.session_state:
    st.session_state["ui_theme"] = "Dark (Espresso Black)"

inject_theme_css(st.session_state["ui_theme"])


@st.fragment(run_every="2s")
def _admin_ws_poller() -> None:
    events = drain_ws_events()
    if events:
        for ev in events:
            etype = ev.get("event")
            data = ev.get("data", {})
            if etype == "new_order":
                st.toast(f"New Order {data.get('order_number')} from {data.get('customer_name')}!")
            elif etype == "reservation_created":
                st.toast(f"New Table Request {data.get('reservation_code')}!")
            elif etype == "inventory_alert":
                st.toast(f"Low Stock: {data.get('name')} ({data.get('current_stock')} {data.get('unit')})")
            elif etype == "notification":
                st.toast(f"{data.get('title')}")
        st.rerun()


def main() -> None:
    token = st.session_state.get("admin_token")
    api = ApiClient(token=token)
    worker = ensure_ws_worker(token)

    with st.sidebar:
        c_logo, c_title = st.columns([1, 2])
        c_logo.image(resolve_asset_path("assets/logo/brew_and_bloom_logo.png"), width=64)
        c_title.markdown("### Admin Portal")
        if worker.connected:
            st.markdown('<span class="bb-live-pill">● Live Sync Connected</span>', unsafe_allow_html=True)
        else:
            st.caption("○ Connecting to live updates...")

        theme_choice = st.radio(
            "Theme Mode",
            ["Dark (Espresso Black)", "Light (Cream & White)"],
            index=0 if st.session_state["ui_theme"].startswith("Dark") else 1,
            horizontal=True,
        )
        if theme_choice != st.session_state["ui_theme"]:
            st.session_state["ui_theme"] = theme_choice
            st.rerun()

        st.divider()

        admin_user = st.session_state.get("admin_user")
        if admin_user:
            st.markdown(f"**Manager:** {admin_user['full_name']}")
            if st.button("Sign Out", use_container_width=True):
                st.session_state.pop("admin_token", None)
                st.session_state.pop("admin_user", None)
                st.rerun()

            nav = st.radio(
                "Operations",
                [
                    "Dashboard",
                    "Order Management",
                    "Menu Management",
                    "Product Management",
                    "Category Management",
                    "Reservation Management",
                    "Inventory Management",
                    "Promotional Offers",
                    "Customer Management",
                    "Feedback Management",
                    "Sales Analytics",
                    "Reports (CSV)",
                    "Admin Profile & Settings",
                ],
            )
        else:
            nav = "Admin Login"

    if not render_backend_health_banner(api):
        return

    if not token:
        page_admin_login(api)
        return

    _admin_ws_poller()

    if nav == "Dashboard":
        page_admin_dashboard(api)
    elif nav == "Order Management":
        page_order_management(api)
    elif nav == "Menu Management":
        page_menu_management(api)
    elif nav == "Product Management":
        page_product_management(api)
    elif nav == "Category Management":
        page_category_management(api)
    elif nav == "Reservation Management":
        page_reservation_management(api)
    elif nav == "Inventory Management":
        page_inventory_management(api)
    elif nav == "Promotional Offers":
        page_promos_management(api)
    elif nav == "Customer Management":
        page_customer_management(api)
    elif nav == "Feedback Management":
        page_feedback_management(api)
    elif nav == "Sales Analytics":
        page_sales_analytics(api)
    elif nav == "Reports (CSV)":
        page_reports(api)
    elif nav == "Admin Profile & Settings":
        page_admin_settings(api)


if __name__ == "__main__":
    main()