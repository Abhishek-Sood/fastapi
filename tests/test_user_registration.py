import pytest
from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

def test_user_registration():
    unique_email = f"user_{uuid.uuid4().hex}@example.com"
    response = client.post("/auth/register", json={
        "email": unique_email,
        "password": "securepassword"
    })
    assert response.status_code == 200, "User registration failed"
    assert "id" in response.json(), "Response should contain user ID"