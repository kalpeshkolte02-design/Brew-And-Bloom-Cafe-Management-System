"""All 15 Customer Application pages for Brew & Bloom."""
from datetime import date, timedelta
import streamlit as st

from frontend.components.ui_components import format_inr, render_order_stepper, status_badge
from frontend.config import resolve_asset_path
from frontend.services.api_client import ApiClient


def _add_to_cart(product: dict, qty: int = 1, notes: str = "") -> None:
    cart = st.session_state.setdefault("cart", {})
    pid = str(product["id"])
    if pid in cart:
        cart[pid]["quantity"] += qty
        if notes:
            cart[pid]["notes"] = notes
    else:
        cart[pid] = {
            "product_id": product["id"],
            "name": product["name"],
            "price": float(product["price"]),
            "image_path": product.get("image_path"),
            "quantity": qty,
            "notes": notes,
        }


def page_home(api: ApiClient) -> None:
    # Hero Split Section
    h1, h2 = st.columns([1.3, 1])
    with h1:
        st.markdown(
            """
            <div class="bb-hero-box">
                <span class="bb-badge bb-badge-green">FRESHLY ROASTED DAILY</span>
                <h1 style="font-size:2.5rem;margin:12px 0 8px 0;">Awaken Your Senses With Every Sip</h1>
                <p style="font-size:1.05rem;opacity:0.9;">
                    Discover single-origin artisan espresso, ceremonial matcha, Italian-inspired bakery & savory kitchen classics.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cta1, cta2, cta3 = st.columns(3)
        if cta1.button("Explore Menu", type="primary", use_container_width=True):
            st.session_state["customer_nav"] = "Menu Explorer"
            st.rerun()
        if cta2.button("Book A Table", use_container_width=True):
            st.session_state["customer_nav"] = "Table Reservations"
            st.rerun()
        if cta3.button("Track Order", use_container_width=True):
            st.session_state["customer_nav"] = "Live Order Tracking"
            st.rerun()
    with h2:
        st.image(resolve_asset_path("assets/images/hero_cafe.png"), use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Farm-to-Cup 4-Card Craft Strip
    st.subheader("Our Craft: From Farm to Cup")
    st_cols = st.columns(4)
    craft_steps = [
        ("🌱", "Drying Beans", "Sun-dried Chikmagalur Arabica cherries selected at peak ripeness."),
        ("🔥", "Roasting Beans", "Small-batch artisan roasting for rich caramel & dark cocoa notes."),
        ("⚙️", "Grinding Beans", "Precision burr-ground to order for every espresso & pour-over."),
        ("☕", "Brewing Coffee", "Extracted at 9 bars with velvety microfoam or 18-hour cold steep."),
    ]
    for col, (icon, title, desc) in zip(st_cols, craft_steps):
        col.markdown(
            f"""
            <div class="bb-story-card">
                <div style="font-size:1.8rem;">{icon}</div>
                <h4 style="margin:6px 0;">{title}</h4>
                <small>{desc}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Browse by Section (Coffee, Bakery, Teas, Savory, Cold Brews)
    st.subheader("Explore Our Sections")
    ok_c, cats = api.get("/api/menu/categories")
    if ok_c and cats:
        sec_cols = st.columns(len(cats))
        for col, cat in zip(sec_cols, cats):
            with col:
                st.markdown(
                    f"""
                    <div class="bb-card" style="text-align:center;">
                        <strong>{cat['name']}</strong>
                        <p style="font-size:0.82rem;margin-top:6px;">{cat.get('description') or ''}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"View {cat['name']}", key=f"home_cat_{cat['id']}", use_container_width=True):
                    st.session_state["selected_cat_id"] = cat["id"]
                    st.session_state["customer_nav"] = "Menu Explorer"
                    st.rerun()

    # Signature & Featured Selections
    st.subheader("Our Signature Coffees & Kitchen Favorites")
    ok_f, featured = api.get("/api/menu/products", params={"featured_only": True, "available_only": True})
    if ok_f and featured:
        cols = st.columns(3)
        for idx, prod in enumerate(featured[:6]):
            with cols[idx % 3]:
                st.image(resolve_asset_path(prod.get("image_path")), use_container_width=True)
                st.markdown(f"**{prod['name']}** — **{format_inr(prod['price'])}**")
                st.caption(prod.get("description") or "")
                b1, b2 = st.columns(2)
                if b1.button("View Details", key=f"home_det_{prod['id']}", use_container_width=True):
                    st.session_state["selected_product_id"] = prod["id"]
                    st.session_state["customer_nav"] = "Product Details"
                    st.rerun()
                if prod.get("in_stock", True):
                    if b2.button("Add to Cart", key=f"home_add_{prod['id']}", type="primary", use_container_width=True):
                        _add_to_cart(prod, 1)
                        st.toast(f"Added {prod['name']} to cart!")
                else:
                    b2.button("Out of Stock", key=f"home_oos_{prod['id']}", disabled=True, use_container_width=True)

    # Active Promos
    ok_p, promos = api.get("/api/promos/active")
    if ok_p and promos:
        st.subheader("Active Café Offers")
        p_cols = st.columns(min(len(promos), 3))
        for col, promo in zip(p_cols, promos[:3]):
            with col:
                st.markdown(
                    f"""
                    <div class="bb-card">
                        <span class="bb-badge bb-badge-green">CODE: {promo['code']}</span>
                        <p style="margin-top:8px;font-weight:600;">{promo.get('description') or 'Special Offer'}</p>
                        <small>Min order: ₹{promo['min_order_amount']:.0f}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # Opening Hours & Location Footer Card
    ok_set, cafe_settings = api.get("/api/analytics/settings")
    if ok_set and isinstance(cafe_settings, dict):
        st.subheader("Visit Brew & Bloom")
        f1, f2, f3 = st.columns(3)
        f1.markdown(
            f"""<div class="bb-card"><strong>Opening Hours</strong><p>{cafe_settings.get('opening_hours', '07:30 AM - 10:00 PM')}</p></div>""",
            unsafe_allow_html=True,
        )
        f2.markdown(
            f"""<div class="bb-card"><strong>Location</strong><p>{cafe_settings.get('address', '42 Botanical Lane, Mumbai')}</p></div>""",
            unsafe_allow_html=True,
        )
        f3.markdown(
            f"""<div class="bb-card"><strong>Reservations & Contact</strong><p>{cafe_settings.get('phone', '+91 22 4890 1122')}</p></div>""",
            unsafe_allow_html=True,
        )


def page_auth(api: ApiClient, mode: str = "login") -> None:
    if mode == "login":
        st.header("Welcome Back to Brew & Bloom")
        with st.form("customer_login_form"):
            email = st.text_input("Email Address", placeholder="customer@brewandbloom.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)
            if submitted:
                ok, res = api.post("/api/auth/login", {"email": email, "password": password})
                if ok:
                    if res["user"]["role"] != "customer":
                        st.warning("This is an admin account. Please use the Admin Portal (port 8502) or a customer account.")
                    st.session_state["token"] = res["access_token"]
                    st.session_state["user"] = res["user"]
                    st.session_state["customer_nav"] = "Home"
                    st.success(f"Welcome, {res['user']['full_name']}!")
                    st.rerun()
                else:
                    st.error(res)
        st.caption("Demo Customer: `customer@brewandbloom.com` / `Customer@123`")
    else:
        st.header("Create Your Brew & Bloom Account")
        with st.form("customer_register_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number (optional)")
            password = st.text_input("Password (min 6 characters)", type="password")
            submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
            if submitted:
                ok, res = api.post(
                    "/api/auth/register",
                    {"full_name": full_name, "email": email, "phone": phone or None, "password": password},
                )
                if ok:
                    st.session_state["token"] = res["access_token"]
                    st.session_state["user"] = res["user"]
                    st.session_state["customer_nav"] = "Home"
                    st.success("Account created! Welcome to Brew & Bloom.")
                    st.rerun()
                else:
                    st.error(res)


def page_menu_and_categories(api: ApiClient) -> None:
    st.header("Menu Explorer & Café Sections")
    ok_c, cats = api.get("/api/menu/categories")
    categories = cats if ok_c and isinstance(cats, list) else []

    if categories:
        cat_cols = st.columns(len(categories) + 1)
        if cat_cols[0].button("All Items", use_container_width=True, type="primary" if st.session_state.get("selected_cat_id") is None else "secondary"):
            st.session_state["selected_cat_id"] = None
            st.rerun()
        for col, cat in zip(cat_cols[1:], categories):
            is_sel = st.session_state.get("selected_cat_id") == cat["id"]
            if col.button(cat["name"], key=f"cat_btn_{cat['id']}", use_container_width=True, type="primary" if is_sel else "secondary"):
                st.session_state["selected_cat_id"] = cat["id"]
                st.rerun()

    f1, f2, f3 = st.columns([3, 1.5, 1.5])
    search_q = f1.text_input("Search coffee, teas, Italian paninis, or bakery...", placeholder="e.g. Matcha, Croissant, Panini")
    avail_only = f2.checkbox("Available only", value=True)
    sort_by = f3.selectbox("Sort by", ["Featured", "Price: Low to High", "Price: High to Low"])

    params = {}
    if st.session_state.get("selected_cat_id"):
        params["category_id"] = st.session_state["selected_cat_id"]
    if search_q:
        params["search"] = search_q
    if avail_only:
        params["available_only"] = True

    ok_p, products = api.get("/api/menu/products", params=params)
    if not ok_p:
        st.error(products)
        return
    if not products:
        st.info("No menu items matched your filters.")
        return

    if sort_by == "Price: Low to High":
        products = sorted(products, key=lambda x: x["price"])
    elif sort_by == "Price: High to Low":
        products = sorted(products, key=lambda x: x["price"], reverse=True)

    cols = st.columns(3)
    for idx, prod in enumerate(products):
        with cols[idx % 3]:
            st.image(resolve_asset_path(prod.get("image_path")), use_container_width=True)
            st.markdown(f"#### {prod['name']}")
            rating_str = f"★ {prod['avg_rating']} ({prod['review_count']})" if prod.get("avg_rating") else "New"
            st.markdown(f"**{format_inr(prod['price'])}** · {prod.get('category_name', '')} · {rating_str}")
            st.caption(prod.get("description") or "")
            if prod.get("allergens") and prod["allergens"] != "None":
                st.caption(f"Allergens: {prod['allergens']}")

            b1, b2 = st.columns(2)
            if b1.button("Details", key=f"menu_det_{prod['id']}", use_container_width=True):
                st.session_state["selected_product_id"] = prod["id"]
                st.session_state["customer_nav"] = "Product Details"
                st.rerun()

            if prod["is_available"] and prod.get("in_stock", True):
                if b2.button("Add to Cart", key=f"menu_add_{prod['id']}", type="primary", use_container_width=True):
                    _add_to_cart(prod, 1)
                    st.toast(f"Added {prod['name']} to cart!")
            else:
                b2.button("Unavailable", key=f"menu_un_{prod['id']}", disabled=True, use_container_width=True)


def page_product_details(api: ApiClient) -> None:
    st.header("Product Details")
    ok_all, all_prods = api.get("/api/menu/products")
    if not ok_all or not all_prods:
        st.info("No products available.")
        return

    prod_map = {p["id"]: p for p in all_prods}
    selected_id = st.session_state.get("selected_product_id") or all_prods[0]["id"]
    if selected_id not in prod_map:
        selected_id = all_prods[0]["id"]

    chosen_id = st.selectbox(
        "Select Product",
        options=list(prod_map.keys()),
        index=list(prod_map.keys()).index(selected_id),
        format_func=lambda pid: f"{prod_map[pid]['name']} ({format_inr(prod_map[pid]['price'])})",
    )
    st.session_state["selected_product_id"] = chosen_id

    ok_p, prod = api.get(f"/api/menu/products/{chosen_id}")
    if not ok_p:
        st.error(prod)
        return

    left, right = st.columns([1.1, 1.4])
    with left:
        st.image(resolve_asset_path(prod.get("image_path")), use_container_width=True)
    with right:
        st.subheader(prod["name"])
        st.markdown(f"**Category:** {prod.get('category_name', 'Café')}")
        st.markdown(f"### {format_inr(prod['price'])}")
        st.write(prod.get("description") or "")
        st.write(f"**Prep Time:** ~{prod['prep_time_minutes']} mins | **Calories:** {prod.get('calories') or 'N/A'} kcal")
        st.write(f"**Allergens:** {prod.get('allergens') or 'None'}")

        if prod["is_available"] and prod.get("in_stock", True):
            st.success("Available & In Stock")
            qty = st.number_input("Quantity", min_value=1, max_value=20, value=1)
            notes = st.text_input("Customization Notes (e.g., Oat milk, extra hot, less sugar)")
            if st.button("Add to Shopping Cart", type="primary"):
                _add_to_cart(prod, int(qty), notes)
                st.success(f"Added {qty} x {prod['name']} to your cart!")
        else:
            st.warning("Currently out of stock or unavailable.")

    st.subheader("Customer Reviews for this Item")
    ok_r, reviews = api.get("/api/reviews", params={"product_id": chosen_id})
    if ok_r and reviews:
        for rev in reviews:
            st.markdown(
                f"""
                <div class="bb-card">
                    <strong>{rev.get('customer_name', 'Guest')}</strong> · {'★' * rev['rating']}{'☆' * (5 - rev['rating'])}
                    <p style="margin:6px 0;">{rev['comment']}</p>
                    {f"<small><strong>Cafe Reply:</strong> {rev['admin_reply']}</small>" if rev.get('admin_reply') else ""}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.caption("No reviews yet for this item.")


def page_cart_and_checkout(api: ApiClient) -> None:
    st.header("Shopping Cart & Checkout")
    cart = st.session_state.get("cart", {})
    if not cart:
        st.info("Your shopping cart is empty. Explore the menu to add fresh coffee or bakery items!")
        if st.button("Explore Menu", type="primary"):
            st.session_state["customer_nav"] = "Menu Explorer"
            st.rerun()
        return

    subtotal = 0.0
    for pid, item in list(cart.items()):
        c1, c2, c3, c4, c5 = st.columns([1, 2.6, 1.2, 1.2, 0.8])
        c1.image(resolve_asset_path(item.get("image_path")), width=68)
        c2.markdown(f"**{item['name']}**")
        if item.get("notes"):
            c2.caption(f"Note: {item['notes']}")
        new_qty = c3.number_input("Qty", min_value=1, max_value=50, value=int(item["quantity"]), key=f"cart_qty_{pid}")
        cart[pid]["quantity"] = int(new_qty)
        line_tot = float(item["price"]) * int(new_qty)
        subtotal += line_tot
        c4.markdown(f"**{format_inr(line_tot)}**")
        if c5.button("✕", key=f"cart_del_{pid}"):
            del cart[pid]
            st.rerun()

    st.divider()
    col_promo, col_summary = st.columns([1.2, 1])
    discount = 0.0
    valid_promo = None

    with col_promo:
        st.subheader("Promo Code")
        promo_input = st.text_input("Have a promo code?", value=st.session_state.get("applied_promo", ""), placeholder="e.g. BLOOM15")
        if st.button("Apply Promo"):
            if promo_input.strip():
                ok_pr, pr_res = api.get("/api/promos/validate", params={"code": promo_input.strip(), "subtotal": subtotal})
                if ok_pr and pr_res.get("valid"):
                    st.session_state["applied_promo"] = pr_res["code"]
                    st.success(pr_res["message"])
                else:
                    st.session_state["applied_promo"] = ""
                    st.error(pr_res.get("message", pr_res) if isinstance(pr_res, dict) else pr_res)

        if st.session_state.get("applied_promo"):
            ok_pr, pr_res = api.get("/api/promos/validate", params={"code": st.session_state["applied_promo"], "subtotal": subtotal})
            if ok_pr and pr_res.get("valid"):
                discount = float(pr_res["discount_amount"])
                valid_promo = pr_res["code"]

    tax = round(max(0.0, subtotal - discount) * 0.05, 2)
    total = round(max(0.0, subtotal - discount) + tax, 2)

    with col_summary:
        st.subheader("Order Summary")
        st.write(f"Subtotal: **{format_inr(subtotal)}**")
        if discount > 0:
            st.write(f"Promo Discount ({valid_promo}): **-{format_inr(discount)}**")
        st.write(f"Taxes (5% GST): **{format_inr(tax)}**")
        st.markdown(f"### Total: {format_inr(total)}")

    st.subheader("Checkout Details")
    if not st.session_state.get("token"):
        st.warning("Please sign in or register to place your order.")
        if st.button("Go to Login", type="primary"):
            st.session_state["customer_nav"] = "Login"
            st.rerun()
        return

    with st.form("checkout_form"):
        o1, o2, o3 = st.columns(3)
        order_type = o1.selectbox("Order Type", ["dine_in", "takeaway", "delivery"], format_func=lambda x: x.replace("_", " ").title())
        table_no = o2.text_input("Table Number (if Dine-In)", placeholder="e.g. T-04")
        pay_method = o3.selectbox("Payment Method", ["card", "upi", "cash"], format_func=lambda x: x.upper())
        instructions = st.text_area("Special Kitchen / Barista Instructions", placeholder="Optional notes...")
        submit_order = st.form_submit_button("Place Order Now", type="primary", use_container_width=True)

        if submit_order:
            payload = {
                "order_type": order_type,
                "table_number": table_no.strip() or None,
                "promo_code": valid_promo,
                "payment_method": pay_method,
                "special_instructions": instructions.strip() or None,
                "items": [
                    {
                        "product_id": it["product_id"],
                        "quantity": it["quantity"],
                        "notes": it.get("notes") or None,
                    }
                    for it in cart.values()
                ],
            }
            ok_ord, ord_res = api.post("/api/orders", payload)
            if ok_ord:
                st.session_state["cart"] = {}
                st.session_state["applied_promo"] = ""
                st.session_state["last_order"] = ord_res
                st.session_state["tracked_order_id"] = ord_res["id"]
                st.session_state["customer_nav"] = "Order Confirmation"
                st.rerun()
            else:
                st.error(ord_res)


def page_order_confirmation(api: ApiClient) -> None:
    st.header("Order Confirmation")
    order = st.session_state.get("last_order")
    if not order:
        st.info("No recent order to display. Check your Order History.")
        return

    st.success(f"Thank you! Your order **{order['order_number']}** has been received and sent to our baristas.")
    st.markdown(
        f"""
        <div class="bb-card">
            <p><strong>Order Number:</strong> {order['order_number']}</p>
            <p><strong>Order Type:</strong> {order['order_type'].replace('_', ' ').title()} {f"(Table {order['table_number']})" if order.get('table_number') else ""}</p>
            <p><strong>Estimated Prep Time:</strong> ~{order['estimated_prep_minutes']} minutes</p>
            <p><strong>Total Paid:</strong> {format_inr(order['total_amount'])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for item in order.get("items", []):
        st.write(f"- {item['quantity']} × **{item['product_name']}** ({format_inr(item['line_total'])})")

    if st.button("Track Live Order Status", type="primary"):
        st.session_state["tracked_order_id"] = order["id"]
        st.session_state["customer_nav"] = "Live Order Tracking"
        st.rerun()


def page_live_order_tracking(api: ApiClient) -> None:
    st.header("Live Order Tracking")
    if not st.session_state.get("token"):
        st.warning("Please sign in to track your orders.")
        return

    ok, orders = api.get("/api/orders/my")
    if not ok:
        st.error(orders)
        return
    if not orders:
        st.info("You have no orders yet.")
        return

    active_first = sorted(orders, key=lambda o: (o["status"] in ("completed", "cancelled"), -o["id"]))
    order_map = {o["id"]: o for o in active_first}
    default_id = st.session_state.get("tracked_order_id")
    if default_id not in order_map:
        default_id = active_first[0]["id"]

    chosen_id = st.selectbox(
        "Select Order to Track",
        options=list(order_map.keys()),
        index=list(order_map.keys()).index(default_id),
        format_func=lambda oid: f"{order_map[oid]['order_number']} — {order_map[oid]['status'].title()} ({format_inr(order_map[oid]['total_amount'])})",
    )
    st.session_state["tracked_order_id"] = chosen_id
    order = order_map[chosen_id]

    st.markdown(f"### Order `{order['order_number']}` {status_badge(order['status'])}", unsafe_allow_html=True)
    render_order_stepper(order["status"])
    st.caption(f"Estimated prep time: ~{order['estimated_prep_minutes']} mins · Last updated: {order['updated_at'][:19].replace('T', ' ')}")

    with st.expander("Order Items", expanded=True):
        for it in order.get("items", []):
            st.write(f"- {it['quantity']} × **{it['product_name']}** — {format_inr(it['line_total'])}")

    if st.button("Refresh Status Now"):
        st.rerun()


def page_reservations(api: ApiClient) -> None:
    st.header("Book A Table")
    if not st.session_state.get("token"):
        st.warning("Please sign in to book a table or view your reservations.")
        return

    user = st.session_state["user"]
    with st.form("reservation_form"):
        c1, c2 = st.columns(2)
        cust_name = c1.text_input("Name", value=user.get("full_name", ""))
        cust_phone = c2.text_input("Phone", value=user.get("phone") or "")
        d1, d2, d3 = st.columns(3)
        res_date = d1.date_input("Date", min_value=date.today(), value=date.today() + timedelta(days=1))
        time_slot = d2.selectbox("Time Slot", ["08:30 AM", "10:00 AM", "12:00 PM", "02:00 PM", "04:30 PM", "06:30 PM", "08:00 PM"])
        party_size = d3.number_input("Party Size", min_value=1, max_value=12, value=2)
        seating = st.selectbox("Seating Preference", ["Indoor Window", "Garden Patio", "Quiet Study Corner", "Barista Counter"])
        requests_txt = st.text_area("Special Requests", placeholder="Birthday table, high chair, etc.")
        submitted = st.form_submit_button("Request Reservation", type="primary", use_container_width=True)

        if submitted:
            ok, res = api.post(
                "/api/reservations",
                {
                    "customer_name": cust_name,
                    "customer_phone": cust_phone or None,
                    "reservation_date": str(res_date),
                    "time_slot": time_slot,
                    "party_size": int(party_size),
                    "seating_preference": seating,
                    "special_requests": requests_txt or None,
                },
            )
            if ok:
                st.success(f"Reservation **{res['reservation_code']}** requested! We will confirm shortly.")
            else:
                st.error(res)

    st.subheader("My Reservations")
    ok_list, my_res = api.get("/api/reservations/my")
    if ok_list and my_res:
        for r in my_res:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(
                    f"""
                    <div class="bb-card">
                        <strong>{r['reservation_code']}</strong> · {r['reservation_date']} at {r['time_slot']} · Party of {r['party_size']}
                        {status_badge(r['status'])}
                        <br><small>Seating: {r['seating_preference']} {f"| Table: {r['table_number']}" if r.get('table_number') else ""}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col2:
                if r["status"] in ("pending", "confirmed"):
                    if st.button("Cancel", key=f"cancel_res_{r['id']}"):
                        ok_c, msg_c = api.post(f"/api/reservations/{r['id']}/cancel")
                        if ok_c:
                            st.success("Reservation cancelled.")
                            st.rerun()
                        else:
                            st.error(msg_c)
    else:
        st.caption("No reservations found.")


def page_order_history(api: ApiClient) -> None:
    st.header("Order History")
    if not st.session_state.get("token"):
        st.warning("Please sign in to view your order history.")
        return

    ok, orders = api.get("/api/orders/my")
    if not ok:
        st.error(orders)
        return
    if not orders:
        st.info("You haven't placed any orders yet.")
        return

    for o in orders:
        with st.expander(f"{o['order_number']} · {o['created_at'][:10]} · {format_inr(o['total_amount'])} · {o['status'].title()}"):
            st.markdown(f"**Status:** {status_badge(o['status'])} | **Type:** {o['order_type'].replace('_', ' ').title()}", unsafe_allow_html=True)
            for it in o.get("items", []):
                st.write(f"- {it['quantity']} × {it['product_name']} ({format_inr(it['line_total'])})")
            c1, c2 = st.columns(2)
            if c1.button("Track Order", key=f"hist_trk_{o['id']}"):
                st.session_state["tracked_order_id"] = o["id"]
                st.session_state["customer_nav"] = "Live Order Tracking"
                st.rerun()
            if c2.button("Reorder Items", key=f"hist_re_{o['id']}", type="primary"):
                for it in o.get("items", []):
                    _add_to_cart({"id": it["product_id"], "name": it["product_name"], "price": it["unit_price"]}, it["quantity"])
                st.session_state["customer_nav"] = "Shopping Cart & Checkout"
                st.rerun()


def page_profile(api: ApiClient) -> None:
    st.header("Customer Profile")
    if not st.session_state.get("token"):
        st.warning("Please sign in to view your profile.")
        return

    ok, user = api.get("/api/auth/me")
    if not ok:
        st.error(user)
        return
    st.session_state["user"] = user

    with st.form("profile_update_form"):
        full_name = st.text_input("Full Name", value=user.get("full_name", ""))
        phone = st.text_input("Phone", value=user.get("phone") or "")
        prefs = st.text_area("Café Preferences (milk type, seating, allergies)", value=user.get("preferences") or "")
        if st.form_submit_button("Save Profile", type="primary"):
            ok_u, res_u = api.put("/api/auth/me", {"full_name": full_name, "phone": phone, "preferences": prefs})
            if ok_u:
                st.session_state["user"] = res_u
                st.success("Profile updated!")
            else:
                st.error(res_u)

    st.subheader("Change Password")
    with st.form("password_change_form"):
        curr_pw = st.text_input("Current Password", type="password")
        new_pw = st.text_input("New Password", type="password")
        if st.form_submit_button("Update Password"):
            ok_pw, res_pw = api.post("/api/auth/change-password", {"current_password": curr_pw, "new_password": new_pw})
            if ok_pw:
                st.success("Password updated successfully.")
            else:
                st.error(res_pw)


def page_reviews(api: ApiClient) -> None:
    st.header("Reviews & Feedback")
    ok_p, prods = api.get("/api/menu/products")
    prod_options = {0: "General Café Experience"}
    if ok_p and prods:
        for p in prods:
            prod_options[p["id"]] = p["name"]

    if st.session_state.get("token"):
        with st.form("submit_review_form"):
            st.subheader("Share Your Experience")
            target_pid = st.selectbox("Item / Experience", options=list(prod_options.keys()), format_func=lambda k: prod_options[k])
            rating = st.slider("Rating", min_value=1, max_value=5, value=5)
            comment = st.text_area("Your Review")
            if st.form_submit_button("Submit Review", type="primary"):
                ok_s, res_s = api.post(
                    "/api/reviews",
                    {"product_id": None if target_pid == 0 else target_pid, "rating": rating, "comment": comment},
                )
                if ok_s:
                    st.success("Thank you for your feedback!")
                    st.rerun()
                else:
                    st.error(res_s)
    else:
        st.info("Sign in to leave a review.")

    st.subheader("Recent Guest Reviews")
    ok_r, reviews = api.get("/api/reviews")
    if ok_r and reviews:
        for rev in reviews:
            item_label = f" · Item: {rev['product_name']}" if rev.get("product_name") else ""
            st.markdown(
                f"""
                <div class="bb-card">
                    <strong>{rev.get('customer_name', 'Guest')}</strong>{item_label} · {'★' * rev['rating']}{'☆' * (5 - rev['rating'])}
                    <p style="margin:6px 0;">{rev['comment']}</p>
                    {f"<small><strong>Brew & Bloom Reply:</strong> {rev['admin_reply']}</small>" if rev.get('admin_reply') else ""}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.caption("No reviews posted yet.")


def page_notifications(api: ApiClient) -> None:
    st.header("Notifications")
    if not st.session_state.get("token"):
        st.warning("Please sign in to view your notifications.")
        return

    c1, c2 = st.columns([4, 1])
    if c2.button("Mark All Read"):
        api.post("/api/notifications/read-all")
        st.rerun()

    ok, notifs = api.get("/api/notifications")
    if not ok:
        st.error(notifs)
        return
    if not notifs:
        st.info("You're all caught up! No notifications yet.")
        return

    for n in notifs:
        badge = "New" if not n["is_read"] else "Read"
        b_cls = "bb-badge-green" if not n["is_read"] else "bb-badge-brown"
        st.markdown(
            f"""
            <div class="bb-card">
                <span class="bb-badge {b_cls}">{badge}</span>
                <strong style="margin-left:8px;">{n['title']}</strong>
                <p style="margin:6px 0;">{n['message']}</p>
                <small>{n['created_at'][:19].replace('T', ' ')}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )