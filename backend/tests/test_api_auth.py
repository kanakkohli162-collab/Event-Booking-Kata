from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_protected_route_without_token_is_refused():
    response = client.get("/api/bookings/me")
    assert response.status_code == 401