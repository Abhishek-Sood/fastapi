import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_user_login():
    response = client.post("/auth/login", data={
        "username": "testuser",
        "password": "testpassword"
    })
    assert response.status_code == 200, "User login failed"
    assert "access_token" in response.json(), "Response should contain access token"