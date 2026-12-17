"""All 14 Admin Application pages for Brew & Bloom."""
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components.ui_components import format_inr, render_kpi_card, status_badge
from frontend.config import resolve_asset_path
from frontend.services.api_client import ApiClient


def page_admin_login(api: ApiClient) -> None:
    st.header("Brew & Bloom — Admin Operations Sign In")
    with st.form("admin_login_form"):
        email = st.text_input("Admin Email", placeholder="admin@brewandbloom.com")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign In to Admin Portal", type="primary", use_container_width=True):
            ok, res = api.post("/api/auth/login", {"email": email, "password": password})
            if ok:
                if res["user"]["role"] != "admin":
                    st.error("Access denied. This portal requires an Admin account.")
                    return
                st.session_state["admin_token"] = res["access_token"]
                st.session_state["admin_user"] = res["user"]
                st.success("Signed in to Admin Portal.")
                st.rerun()
            else:
                st.error(res)
    st.caption("Demo Admin: `admin@brewandbloom.com` / `Admin@123`")


def page_admin_dashboard(api: ApiClient) -> None:
    st.header("Operations Dashboard")
    ok, kpis = api.get("/api/analytics/dashboard")
    if not ok:
        st.error(kpis)
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Today's Revenue", format_inr(kpis["today_revenue"]), f"{kpis['today_orders']} orders today")
    with c2:
        render_kpi_card("Active Orders", str(kpis["active_orders"]), f"Avg order {format_inr(kpis['avg_order_value'])}")
    with c3:
        render_kpi_card("Pending Reservations", str(kpis["pending_reservations"]), "Awaiting table confirmation")
    with c4:
        render_kpi_card("Low Stock Alerts", str(kpis["low_stock_count"]), f"{kpis['total_customers']} registered guests")

    st.markdown("<br>", unsafe_allow_html=True)
    ch1, ch2 = st.columns([1.4, 1])

    with ch1:
        st.subheader("Daily Revenue Trend")
        if kpis["daily_revenue"]:
            df_rev = pd.DataFrame(kpis["daily_revenue"])
            fig = px.area(
                df_rev,
                x="date",
                y="revenue",
                markers=True,
                color_discrete_sequence=["#4A2C2A"],
                labels={"date": "Date", "revenue": "Revenue (₹)"},
            )
            fig.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FAF6F0", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No completed revenue data yet. Orders will appear here in real time.")

    with ch2:
        st.subheader("Order Status Breakdown")
        if kpis["status_breakdown"]:
            df_st = pd.DataFrame(
                [{"status": k.title(), "count": v} for k, v in kpis["status_breakdown"].items()]
            )
            fig2 = px.pie(
                df_st,
                names="status",
                values="count",
                hole=0.45,
                color_discrete_sequence=["#4A2C2A", "#4F7942", "#C48A52", "#8C5A3C", "#D4A373"],
            )
            fig2.update_layout(paper_bgcolor="#FAF6F0", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No orders recorded yet.")


def page_menu_management(api: ApiClient) -> None:
    st.header("Menu Availability & Featured Controls")
    st.caption("Changes made here are broadcast immediately to all connected Customer apps via WebSockets.")

    ok, products = api.get("/api/menu/products")
    if not ok:
        st.error(products)
        return

    for p in products:
        c1, c2, c3, c4, c5 = st.columns([0.8, 2.5, 1.2, 1.2, 1.2])
        c1.image(resolve_asset_path(p.get("image_path")), width=56)
        c2.markdown(f"**{p['name']}**\n\n{p.get('category_name', '')} · {format_inr(p['price'])}")
        c3.markdown(status_badge("Available" if p["is_available"] else "Unavailable"), unsafe_allow_html=True)

        lbl_avail = "Disable" if p["is_available"] else "Enable"
        if c4.button(lbl_avail, key=f"tog_av_{p['id']}", use_container_width=True):
            ok_u, res_u = api.put(f"/api/menu/products/{p['id']}", {"is_available": not p["is_available"]})
            if ok_u:
                st.toast(f"Updated availability for {p['name']}")
                st.rerun()
            else:
                st.error(res_u)

        lbl_feat = "Unfeature" if p["is_featured"] else "Feature"
        if c5.button(lbl_feat, key=f"tog_ft_{p['id']}", use_container_width=True):
            ok_f, res_f = api.put(f"/api/menu/products/{p['id']}", {"is_featured": not p["is_featured"]})
            if ok_f:
                st.toast(f"Updated featured flag for {p['name']}")
                st.rerun()
            else:
                st.error(res_f)


def page_product_management(api: ApiClient) -> None:
    st.header("Product Management")
    ok_c, cats = api.get("/api/menu/categories", params={"include_inactive": True})
    categories = cats if ok_c else []
    cat_map = {c["id"]: c["name"] for c in categories}

    with st.expander("Add New Product", expanded=False):
        with st.form("create_product_form"):
            p_name = st.text_input("Product Name")
            c1, c2, c3 = st.columns(3)
            p_cat = c1.selectbox("Category", options=list(cat_map.keys()), format_func=lambda k: cat_map[k])
            p_price = c2.number_input("Price (₹)", min_value=10.0, value=220.0, step=10.0)
            p_prep = c3.number_input("Prep Time (mins)", min_value=1, max_value=60, value=5)
            p_desc = st.text_area("Description")
            p_all = st.text_input("Allergens", value="None")
            p_img = st.selectbox(
                "Local Image Asset",
                [
                    "assets/images/espresso.png",
                    "assets/images/cappuccino.png",
                    "assets/images/iced_latte.png",
                    "assets/images/matcha_latte.png",
                    "assets/images/cold_brew.png",
                    "assets/images/butter_croissant.png",
                    "assets/images/blueberry_muffin.png",
                    "assets/images/chocolate_tart.png",
                    "assets/images/avocado_toast.png",
                    "assets/images/paneer_panini.png",
                    "assets/images/chamomile_tea.png",
                    "assets/images/earl_grey.png",
                ],
            )
            p_feat = st.checkbox("Featured on Home Page", value=False)
            if st.form_submit_button("Create Product", type="primary"):
                ok_cr, res_cr = api.post(
                    "/api/menu/products",
                    {
                        "category_id": p_cat,
                        "name": p_name,
                        "description": p_desc,
                        "price": p_price,
                        "prep_time_minutes": int(p_prep),
                        "allergens": p_all,
                        "image_path": p_img,
                        "is_available": True,
                        "is_featured": p_feat,
                    },
                )
                if ok_cr:
                    st.success(f"Product '{res_cr['name']}' created!")
                    st.rerun()
                else:
                    st.error(res_cr)

    ok_p, products = api.get("/api/menu/products")
    if ok_p and products:
        st.subheader("Edit Existing Products")
        for prod in products:
            with st.expander(f"{prod['name']} — {format_inr(prod['price'])} ({prod.get('category_name', '')})"):
                with st.form(f"edit_prod_{prod['id']}"):
                    e1, e2 = st.columns(2)
                    new_name = e1.text_input("Name", value=prod["name"])
                    new_price = e2.number_input("Price (₹)", min_value=1.0, value=float(prod["price"]), step=5.0)
                    new_desc = st.text_area("Description", value=prod.get("description") or "")
                    if st.form_submit_button("Save Changes", type="primary"):
                        ok_u, res_u = api.put(
                            f"/api/menu/products/{prod['id']}",
                            {"name": new_name, "price": new_price, "description": new_desc},
                        )
                        if ok_u:
                            st.success("Product updated!")
                            st.rerun()
                        else:
                            st.error(res_u)


def page_category_management(api: ApiClient) -> None:
    st.header("Category Management")
    with st.form("create_cat_form"):
        c1, c2 = st.columns([2, 1])
        name = c1.text_input("New Category Name")
        order = c2.number_input("Display Order", min_value=0, value=6)
        desc = st.text_input("Description")
        if st.form_submit_button("Create Category", type="primary"):
            ok, res = api.post("/api/menu/categories", {"name": name, "description": desc, "display_order": int(order)})
            if ok:
                st.success(f"Category '{res['name']}' added!")
                st.rerun()
            else:
                st.error(res)

    ok_c, cats = api.get("/api/menu/categories", params={"include_inactive": True})
    if ok_c and cats:
        for cat in cats:
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.markdown(f"**{cat['name']}** (Order: {cat['display_order']})\n\n{cat.get('description') or ''}")
            c2.markdown(status_badge("Active" if cat["is_active"] else "Hidden"), unsafe_allow_html=True)
            if c3.button("Toggle", key=f"cat_tog_{cat['id']}"):
                api.put(f"/api/menu/categories/{cat['id']}", {"is_active": not cat["is_active"]})
                st.rerun()


def page_order_management(api: ApiClient) -> None:
    st.header("Live Order Management")
    status_filter = st.selectbox("Filter by Status", ["all", "pending", "confirmed", "preparing", "ready", "completed", "cancelled"])
    ok, orders = api.get("/api/orders", params={"status_filter": status_filter})
    if not ok:
        st.error(orders)
        return
    if not orders:
        st.info("No orders in this filter.")
        return

    transitions = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["preparing", "cancelled"],
        "preparing": ["ready", "cancelled"],
        "ready": ["completed"],
        "completed": [],
        "cancelled": [],
    }

    action_labels = {
        ("pending", "confirmed"): "✓ Accept Order",
        ("pending", "cancelled"): "✕ Reject Order",
        ("confirmed", "preparing"): "Start Preparing",
        ("confirmed", "cancelled"): "Cancel Order",
        ("preparing", "ready"): "Mark Ready",
        ("preparing", "cancelled"): "Cancel Order",
        ("ready", "completed"): "Mark Completed",
    }

    for o in orders:
        with st.container():
            st.markdown(
                f"""
                <div class="bb-card">
                    <strong>{o['order_number']}</strong> · {o.get('customer_name', 'Customer')} · {o['order_type'].replace('_', ' ').title()}
                    {f"(Table {o['table_number']})" if o.get('table_number') else ""} · <strong>{format_inr(o['total_amount'])}</strong>
                    {status_badge(o['status'])}
                </div>
                """,
                unsafe_allow_html=True,
            )
            col_items, col_act = st.columns([2, 1.4])
            with col_items:
                for it in o.get("items", []):
                    st.write(f"- {it['quantity']} × {it['product_name']} ({format_inr(it['line_total'])})")
                if o.get("special_instructions"):
                    st.caption(f"Instructions: {o['special_instructions']}")
            with col_act:
                allowed = transitions.get(o["status"], [])
                if allowed:
                    btn_cols = st.columns(len(allowed))
                    for bcol, nxt in zip(btn_cols, allowed):
                        b_type = "primary" if nxt != "cancelled" else "secondary"
                        lbl = action_labels.get((o["status"], nxt), f"Mark {nxt.title()}")
                        if bcol.button(lbl, key=f"ord_{o['id']}_{nxt}", type=b_type, use_container_width=True):
                            ok_up, res_up = api.patch(f"/api/orders/{o['id']}/status", {"status": nxt})
                            if ok_up:
                                st.toast(f"{o['order_number']} -> {lbl}")
                                st.rerun()
                            else:
                                st.error(res_up)
                else:
                    st.caption("Order finalized.")


def page_reservation_management(api: ApiClient) -> None:
    st.header("Table Reservation Management")
    status_filter = st.selectbox("Filter Reservations", ["all", "pending", "confirmed", "seated", "completed", "cancelled"])
    ok, reservations = api.get("/api/reservations", params={"status_filter": status_filter})
    if not ok:
        st.error(reservations)
        return
    if not reservations:
        st.info("No reservations found.")
        return

    for r in reservations:
        with st.expander(f"{r['reservation_code']} · {r['customer_name']} · {r['reservation_date']} {r['time_slot']} · Party {r['party_size']} ({r['status'].title()})"):
            with st.form(f"res_adm_{r['id']}"):
                c1, c2 = st.columns(2)
                new_status = c1.selectbox(
                    "Status",
                    ["pending", "confirmed", "seated", "completed", "cancelled"],
                    index=["pending", "confirmed", "seated", "completed", "cancelled"].index(r["status"]),
                )
                table_no = c2.text_input("Assign Table Number", value=r.get("table_number") or "")
                st.caption(f"Preference: {r['seating_preference']} | Phone: {r.get('customer_phone') or 'N/A'}")
                if r.get("special_requests"):
                    st.caption(f"Requests: {r['special_requests']}")
                if st.form_submit_button("Update Reservation", type="primary"):
                    ok_u, res_u = api.patch(
                        f"/api/reservations/{r['id']}",
                        {"status": new_status, "table_number": table_no.strip() or None},
                    )
                    if ok_u:
                        st.success("Reservation updated and customer notified!")
                        st.rerun()
                    else:
                        st.error(res_u)


def page_inventory_management(api: ApiClient) -> None:
    st.header("Inventory Management")
    ok, items = api.get("/api/inventory")
    if not ok:
        st.error(items)
        return

    if items:
        df = pd.DataFrame(items)[["name", "current_stock", "unit", "reorder_level", "is_low_stock", "supplier_name"]]
        st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Quick Restock")
    for ing in items:
        c1, c2, c3, c4 = st.columns([2.5, 1.2, 1.2, 1])
        alert = " ⚠️ LOW" if ing["is_low_stock"] else ""
        c1.markdown(f"**{ing['name']}**{alert}\n\nStock: {ing['current_stock']} {ing['unit']} (Reorder ≤ {ing['reorder_level']})")
        add_qty = c2.number_input("Add Qty", min_value=1.0, value=100.0, step=10.0, key=f"restock_qty_{ing['id']}")
        if c3.button("Restock", key=f"restock_btn_{ing['id']}", type="primary", use_container_width=True):
            ok_r, res_r = api.post(f"/api/inventory/{ing['id']}/restock", {"quantity_added": add_qty})
            if ok_r:
                st.success(f"Restocked {ing['name']}!")
                st.rerun()
            else:
                st.error(res_r)

    with st.expander("Add New Ingredient"):
        with st.form("add_ing_form"):
            i_name = st.text_input("Ingredient Name")
            c1, c2, c3 = st.columns(3)
            i_unit = c1.text_input("Unit (grams, ml, pcs)")
            i_stock = c2.number_input("Initial Stock", min_value=0.0, value=500.0)
            i_reorder = c3.number_input("Reorder Level", min_value=0.0, value=100.0)
            i_sup = st.text_input("Supplier Name")
            if st.form_submit_button("Add Ingredient", type="primary"):
                ok_a, res_a = api.post(
                    "/api/inventory",
                    {
                        "name": i_name,
                        "unit": i_unit,
                        "current_stock": i_stock,
                        "reorder_level": i_reorder,
                        "supplier_name": i_sup or None,
                    },
                )
                if ok_a:
                    st.success("Ingredient added!")
                    st.rerun()
                else:
                    st.error(res_a)


def page_promos_management(api: ApiClient) -> None:
    st.header("Promotional Offers")
    with st.form("create_promo_form"):
        c1, c2, c3 = st.columns(3)
        code = c1.text_input("Promo Code", placeholder="SUMMER20")
        dtype = c2.selectbox("Discount Type", ["percentage", "fixed"])
        dval = c3.number_input("Discount Value", min_value=1.0, value=15.0)
        c4, c5 = st.columns(2)
        min_amt = c4.number_input("Min Order Amount (₹)", min_value=0.0, value=250.0)
        max_uses = c5.number_input("Max Uses", min_value=1, value=200)
        desc = st.text_input("Description")
        if st.form_submit_button("Create Promo Offer", type="primary"):
            ok, res = api.post(
                "/api/promos",
                {
                    "code": code,
                    "description": desc,
                    "discount_type": dtype,
                    "discount_value": dval,
                    "min_order_amount": min_amt,
                    "max_uses": int(max_uses),
                },
            )
            if ok:
                st.success(f"Promo '{res['code']}' created!")
                st.rerun()
            else:
                st.error(res)

    ok_p, promos = api.get("/api/promos")
    if ok_p and promos:
        for p in promos:
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.markdown(f"**{p['code']}** — {p.get('description') or ''} (Used {p['times_used']}/{p['max_uses']})")
            c2.markdown(status_badge("Active" if p["is_active"] else "Inactive"), unsafe_allow_html=True)
            if c3.button("Toggle", key=f"promo_tog_{p['id']}"):
                api.put(f"/api/promos/{p['id']}", {"is_active": not p["is_active"]})
                st.rerun()


def page_customer_management(api: ApiClient) -> None:
    st.header("Customer Management")
    ok, customers = api.get("/api/customers")
    if not ok:
        st.error(customers)
        return
    if not customers:
        st.info("No registered customers yet.")
        return

    df = pd.DataFrame(customers)[["id", "full_name", "email", "phone", "order_count", "total_spend", "is_active"]]
    st.dataframe(df, use_container_width=True, hide_index=True)

    for c in customers:
        col1, col2 = st.columns([4, 1])
        col1.write(f"**{c['full_name']}** ({c['email']}) — Orders: {c['order_count']} · Spend: {format_inr(c['total_spend'])}")
        lbl = "Deactivate" if c["is_active"] else "Activate"
        if col2.button(lbl, key=f"cust_tog_{c['id']}"):
            api.patch(f"/api/customers/{c['id']}/toggle-active")
            st.rerun()


def page_feedback_management(api: ApiClient) -> None:
    st.header("Feedback & Reviews Management")
    ok, reviews = api.get("/api/reviews/admin")
    if not ok:
        st.error(reviews)
        return
    if not reviews:
        st.info("No customer reviews submitted yet.")
        return

    for rev in reviews:
        with st.expander(f"{'★' * rev['rating']} · {rev.get('customer_name', 'Guest')} · {rev.get('product_name') or 'General Café'}"):
            st.write(rev["comment"])
            with st.form(f"rep_rev_{rev['id']}"):
                reply = st.text_area("Official Admin Reply", value=rev.get("admin_reply") or "")
                visible = st.checkbox("Visible on Customer App", value=rev["is_visible"])
                if st.form_submit_button("Save Reply & Visibility", type="primary"):
                    ok_u, res_u = api.patch(f"/api/reviews/{rev['id']}", {"admin_reply": reply, "is_visible": visible})
                    if ok_u:
                        st.success("Review updated!")
                        st.rerun()
                    else:
                        st.error(res_u)


def page_sales_analytics(api: ApiClient) -> None:
    st.header("Sales Analytics")
    ok, kpis = api.get("/api/analytics/dashboard")
    if not ok:
        st.error(kpis)
        return

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Top-Selling Products")
        if kpis["top_products"]:
            df_top = pd.DataFrame(kpis["top_products"])
            fig = px.bar(
                df_top,
                x="revenue",
                y="product_name",
                orientation="h",
                color_discrete_sequence=["#4F7942"],
                labels={"revenue": "Revenue (₹)", "product_name": "Product"},
            )
            fig.update_layout(paper_bgcolor="#FAF6F0", plot_bgcolor="#FFFFFF")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No product sales data yet.")

    with c2:
        st.subheader("Revenue by Category")
        if kpis["category_revenue"]:
            df_cat = pd.DataFrame(kpis["category_revenue"])
            fig2 = px.bar(
                df_cat,
                x="category_name",
                y="revenue",
                color_discrete_sequence=["#4A2C2A"],
                labels={"category_name": "Category", "revenue": "Revenue (₹)"},
            )
            fig2.update_layout(paper_bgcolor="#FAF6F0", plot_bgcolor="#FFFFFF")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No category sales data yet.")


def page_reports(api: ApiClient) -> None:
    st.header("Downloadable Operations Reports (CSV)")
    st.write("Export real-time MySQL data formatted via Pandas for accounting and inventory audits.")

    for rtype, label in [("orders", "Orders & Revenue Ledger"), ("inventory", "Inventory Stock Report"), ("customers", "Customer Spend Report")]:
        c1, c2 = st.columns([3, 1.2])
        c1.markdown(f"**{label}**")
        ok, csv_data = api.get("/api/analytics/reports/csv", params={"report_type": rtype})
        if ok:
            c2.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"brew_and_bloom_{rtype}.csv",
                mime="text/csv",
                use_container_width=True,
            )


def page_admin_settings(api: ApiClient) -> None:
    st.header("Admin Profile & Café Settings")
    ok_me, me = api.get("/api/auth/me")
    if ok_me:
        st.subheader("Admin Profile")
        with st.form("adm_prof_form"):
            name = st.text_input("Full Name", value=me.get("full_name", ""))
            phone = st.text_input("Phone", value=me.get("phone") or "")
            if st.form_submit_button("Update Profile", type="primary"):
                ok_u, _ = api.put("/api/auth/me", {"full_name": name, "phone": phone})
                if ok_u:
                    st.success("Profile updated!")

    st.subheader("Café Operational Settings")
    ok_s, settings_map = api.get("/api/analytics/settings")
    if ok_s and isinstance(settings_map, dict):
        with st.form("cafe_settings_form"):
            hours = st.text_input("Opening Hours", value=settings_map.get("opening_hours", ""))
            address = st.text_input("Address", value=settings_map.get("address", ""))
            phone_c = st.text_input("Café Phone", value=settings_map.get("phone", ""))
            if st.form_submit_button("Save Café Settings", type="primary"):
                ok_sv, _ = api.put(
                    "/api/analytics/settings",
                    {"opening_hours": hours, "address": address, "phone": phone_c},
                )
                if ok_sv:
                    st.success("Café settings saved!")
                    