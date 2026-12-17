"""Brew & Bloom - Customer Application (Streamlit, Port 8501)."""
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st

from frontend.components.ui_components import inject_theme_css, render_backend_health_banner
from frontend.components.ws_listener import drain_ws_events, ensure_ws_worker
from frontend.config import resolve_asset_path
from frontend.pages.customer_pages import (
    page_auth,
    page_cart_and_checkout,
    page_home,
    page_live_order_tracking,
    page_menu_and_categories,
    page_notifications,
    page_order_confirmation,
    page_order_history,
    page_product_details,
    page_profile,
    page_reservations,
    page_reviews,
)
from frontend.services.api_client import ApiClient

st.set_page_config(
    page_title="Brew & Bloom — Café & Bakery",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "ui_theme" not in st.session_state:
    st.session_state["ui_theme"] = "Dark (Espresso Black)"

inject_theme_css(st.session_state["ui_theme"])


@st.fragment(run_every="2s")
def _live_ws_poller() -> None:
    events = drain_ws_events()
    if events:
        for ev in events:
            etype = ev.get("event")
            data = ev.get("data", {})
            if etype == "order_status_updated":
                st.toast(f"Order {data.get('order_number')} is now {str(data.get('status', '')).title()}!")
            elif etype == "menu_updated":
                st.toast("Menu updated live by Café!")
            elif etype == "reservation_updated":
                st.toast(f"Reservation {data.get('reservation_code')} is {data.get('status')}!")
            elif etype == "notification":
                st.toast(f"{data.get('title')}: {data.get('message')}")
        st.rerun()


def main() -> None:
    token = st.session_state.get("token")
    api = ApiClient(token=token)
    worker = ensure_ws_worker(token)

    with st.sidebar:
        c_logo, c_title = st.columns([1, 2])
        c_logo.image(resolve_asset_path("assets/logo/brew_and_bloom_logo.png"), width=68)
        c_title.markdown("### Brew & Bloom")
        if worker.connected:
            st.markdown('<span class="bb-live-pill">● Live Sync Connected</span>', unsafe_allow_html=True)
        else:
            st.caption("○ Connecting to live updates...")

        # Black & White Theme Toggle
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

        user = st.session_state.get("user")
        if user:
            st.markdown(f"**Signed in:** {user['full_name']}")
            if st.button("Sign Out", use_container_width=True):
                st.session_state.pop("token", None)
                st.session_state.pop("user", None)
                st.session_state["customer_nav"] = "Home"
                st.rerun()

        cart_count = sum(it["quantity"] for it in st.session_state.get("cart", {}).values())
        nav_items = [
            "Home",
            "Menu Explorer",
            "Product Details",
            f"Shopping Cart ({cart_count})" if cart_count else "Shopping Cart & Checkout",
            "Live Order Tracking",
            "Table Reservations",
            "Order History",
            "Reviews & Feedback",
            "Notifications",
            "Customer Profile",
        ]
        if not user:
            nav_items.extend(["Login", "Register"])

        current = st.session_state.get("customer_nav", "Home")
        if current == "Shopping Cart & Checkout" and cart_count:
            current = f"Shopping Cart ({cart_count})"
        if current not in nav_items and current != "Order Confirmation":
            current = "Home"

        if current != "Order Confirmation":
            choice = st.radio("Navigation", nav_items, index=nav_items.index(current))
            st.session_state["customer_nav"] = choice
        else:
            if st.button("← Back to Home"):
                st.session_state["customer_nav"] = "Home"
                st.rerun()

    if not render_backend_health_banner(api):
        return

    _live_ws_poller()

    nav = st.session_state.get("customer_nav", "Home")
    if nav == "Home":
        page_home(api)
    elif nav == "Menu Explorer":
        page_menu_and_categories(api)
    elif nav == "Product Details":
        page_product_details(api)
    elif nav.startswith("Shopping Cart"):
        page_cart_and_checkout(api)
    elif nav == "Order Confirmation":
        page_order_confirmation(api)
    elif nav == "Live Order Tracking":
        page_live_order_tracking(api)
    elif nav == "Table Reservations":
        page_reservations(api)
    elif nav == "Order History":
        page_order_history(api)
    elif nav == "Reviews & Feedback":
        page_reviews(api)
    elif nav == "Notifications":
        page_notifications(api)
    elif nav == "Customer Profile":
        page_profile(api)
    elif nav == "Login":
        page_auth(api, mode="login")
    elif nav == "Register":
        page_auth(api, mode="register")


if __name__ == "__main__":
    main()