"""Table reservation and conflict prevention tests."""
from datetime import date, timedelta
from tests.conftest import get_auth_headers


def test_reservation_conflict_prevention(client):
    cust_headers = get_auth_headers(client, "customer@brewandbloom.com", "Customer@123")
    tomorrow = str(date.today() + timedelta(days=2))

    payload = {
        "customer_name": "Maya Kapoor",
        "reservation_date": tomorrow,
        "time_slot": "06:30 PM",
        "party_size": 2,
        "seating_preference": "Indoor Window",
    }
    res1 = client.post("/api/reservations", headers=cust_headers, json=payload)
    assert res1.status_code == 201, res1.text

    # Duplicate slot by same customer should return 409 Conflict
    res2 = client.post("/api/reservations", headers=cust_headers, json=payload)
    assert res2.status_code == 409
