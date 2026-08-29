"""Dashboard endpoint integration tests."""

from fastapi.testclient import TestClient


def test_dashboard_requires_auth(client: TestClient) -> None:
    """Unsigned callers cannot load the dashboard."""
    response = client.get("/api/v1/dashboard")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_dashboard_returns_stub_for_signed_in_user(client: TestClient) -> None:
    """Signed-in user gets display_name with empty/zero stub metrics."""
    signup = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "dash@example.com",
            "password": "securepass1",
            "display_name": "Dash User",
        },
    )
    assert signup.status_code == 201
    token = signup.json()["access_token"]

    response = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "display_name": "Dash User",
        "streak_days": 0,
        "xp": 0,
        "continue": None,
        "today_plan": [],
        "habits": [],
        "recent_notes": [],
    }
