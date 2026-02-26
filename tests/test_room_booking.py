import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_access_token

client = TestClient(app)

def get_test_token():
    return create_access_token({"sub": "testuser@example.com"})

def get_admin_token():
    return create_access_token({"sub": "adminuser"})

def setup_room():
    token = get_admin_token()
    hotel_response = client.post("/hotels", json={
        "name": "Setup Hotel",
        "location": "Setup City"
    }, headers={"Authorization": f"Bearer {token}"})
    assert hotel_response.status_code == 200, "Setup hotel creation failed"
    hotel_id = hotel_response.json()["id"]

    room_response = client.post(f"/hotels/{hotel_id}/rooms", json={
        "room_number": 101,
        "price": 100.0
    }, headers={"Authorization": f"Bearer {token}"})
    assert room_response.status_code == 200, "Setup room creation failed"
    return room_response.json()["id"]

def setup_booking():
    room_id = setup_room()
    token = get_admin_token()
    booking_response = client.post("/bookings", json={
        "room_id": room_id,
        "from_date": "2026-02-20",
        "to_date": "2026-02-25"
    }, headers={"Authorization": f"Bearer {token}"})
    assert booking_response.status_code == 200, "Setup booking creation failed"
    return booking_response.json()["id"]

def test_book_room():
    room_id = setup_room()
    token = get_admin_token()
    response = client.post("/bookings", json={
        "room_id": room_id,
        "from_date": "2026-02-20",
        "to_date": "2026-02-25"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "Room booking failed"
    assert "id" in response.json(), "Response should contain booking ID"

def test_cancel_booking():
    booking_id = setup_booking()
    token = get_admin_token()
    response = client.delete(f"/bookings/{booking_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "Booking cancellation failed"