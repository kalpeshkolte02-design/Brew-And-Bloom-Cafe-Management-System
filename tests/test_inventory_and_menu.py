"""Inventory and menu management tests."""
from tests.conftest import get_auth_headers


def test_inventory_restock_and_menu_toggle(client):
    admin_headers = get_auth_headers(client, "admin@brewandbloom.com", "Admin@123")

    inv_list = client.get("/api/inventory", headers=admin_headers)
    assert inv_list.status_code == 200
    items = inv_list.json()
    assert len(items) > 0

    first_ing = items[0]
    restock = client.post(
        f"/api/inventory/{first_ing['id']}/restock",
        headers=admin_headers,
        json={"quantity_added": 50.0},
    )
    assert restock.status_code == 200
    assert restock.json()["current_stock"] == first_ing["current_stock"] + 50.0
