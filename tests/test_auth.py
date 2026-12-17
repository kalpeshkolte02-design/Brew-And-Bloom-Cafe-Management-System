"""Authentication and role-permission tests."""
from tests.conftest import get_auth_headers


def test_register_and_login_customer(client):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Rohan Sharma",
            "email": "rohan.test@example.com",
            "phone": "9876543210",
            "password": "Password123!",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["user"]["role"] == "customer"
    assert "access_token" in data

    login_resp = client.post(
        "/api/auth/login",
        json={"email": "rohan.test@example.com", "password": "Password123!"},
    )
    assert login_resp.status_code == 200


def test_customer_cannot_access_admin_endpoints(client):
    headers = get_auth_headers(client, "customer@brewandbloom.com", "Customer@123")
    resp = client.get("/api/analytics/dashboard", headers=headers)
    assert resp.status_code == 403
