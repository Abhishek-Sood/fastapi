import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_access_token

client = TestClient(app)

def get_test_token():
    return create_access_token({"sub": "testuser@example.com"})

def get_admin_token():
    return create_access_token({"sub": "adminuser"})

def setup_hotel():
    token = get_admin_token()
    response = client.post("/hotels", json={
        "name": "Setup Hotel",
        "location": "Setup City"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "Setup hotel creation failed"
    return response.json()["id"]

def test_create_hotel():
    token = get_admin_token()
    response = client.post("/hotels", json={
        "name": "Test Hotel",
        "location": "Test City"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "Hotel creation failed"
    assert "id" in response.json(), "Response should contain hotel ID"

def test_delete_hotel():
    hotel_id = setup_hotel()
    token = get_admin_token()
    response = client.delete(f"/hotels/{hotel_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "Hotel deletion failed"