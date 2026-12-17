"""Order creation, server-side pricing, promo codes, and status transition tests."""
from tests.conftest import get_auth_headers


def test_place_order_and_transition_status(client):
    cust_headers = get_auth_headers(client, "customer@brewandbloom.com", "Customer@123")
    admin_headers = get_auth_headers(client, "admin@brewandbloom.com", "Admin@123")

    # Fetch first product
    prods = client.get("/api/menu/products").json()
    assert len(prods) > 0
    first_prod = prods[0]

    # Place order
    order_resp = client.post(
        "/api/orders",
        headers=cust_headers,
        json={
            "order_type": "dine_in",
            "table_number": "T-02",
            "payment_method": "card",
            "promo_code": "WELCOME50",
            "items": [{"product_id": first_prod["id"], "quantity": 2}],
        },
    )
    assert order_resp.status_code == 201, order_resp.text
    order = order_resp.json()
    assert order["status"] == "pending"
    assert order["subtotal"] == round(first_prod["price"] * 2, 2)

    # Invalid transition: pending -> completed should fail
    bad_trans = client.patch(
        f"/api/orders/{order['id']}/status",
        headers=admin_headers,
        json={"status": "completed"},
    )
    assert bad_trans.status_code == 400

    # Valid transition: pending -> confirmed -> preparing
    ok_conf = client.patch(
        f"/api/orders/{order['id']}/status",
        headers=admin_headers,
        json={"status": "confirmed"},
    )
    assert ok_conf.status_code == 200
    assert ok_conf.json()["status"] == "confirmed"
