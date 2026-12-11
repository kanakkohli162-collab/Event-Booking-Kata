import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_register_endpoint_returns_201():
    email = f"{uuid.uuid4().hex}@example.com"
    response = client.post(
        "/api/auth/register",
        json={"name": "Test", "email": email, "password": "secret123"},
    )
    assert response.status_code == 201
    assert response.json()["email"] == email