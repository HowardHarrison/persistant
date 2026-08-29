"""Auth endpoint integration tests."""

from fastapi.testclient import TestClient


def test_sign_up_login_me_and_log_out(client: TestClient) -> None:
    """Full public auth cycle: signup → me → login → logout → me rejected."""
    signup = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "student@example.com",
            "password": "securepass1",
            "display_name": "Student",
        },
    )
    assert signup.status_code == 201
    body = signup.json()
    assert body["token_type"] == "bearer"
    assert body["display_name"] == "Student"
    assert body["expires_in"] > 0
    token = body["access_token"]

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me.status_code == 200
    assert me.json() == {
        "id": body["user_id"],
        "email": "student@example.com",
        "display_name": "Student",
    }

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "student@example.com", "password": "securepass1"},
    )
    assert login.status_code == 200
    assert login.json()["display_name"] == "Student"

    logout = client.delete(
        "/api/v1/auth/session",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout.status_code == 204

    me_after = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_after.status_code == 401
    assert me_after.json()["error"]["code"] == "UNAUTHENTICATED"


def test_sign_up_duplicate_email_returns_conflict(client: TestClient) -> None:
    """Signing up twice with the same email should return CONFLICT."""
    payload = {
        "email": "dup@example.com",
        "password": "securepass1",
        "display_name": "One",
    }
    assert client.post("/api/v1/auth/signup", json=payload).status_code == 201
    again = client.post("/api/v1/auth/signup", json=payload)
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "CONFLICT"


def test_log_in_with_wrong_password_returns_unauthenticated(
    client: TestClient,
) -> None:
    """Wrong password should not leak whether the email exists."""
    client.post(
        "/api/v1/auth/signup",
        json={
            "email": "user@example.com",
            "password": "securepass1",
            "display_name": "User",
        },
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "wrongpass1"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_me_without_token_returns_unauthenticated(client: TestClient) -> None:
    """Protected /auth/me requires a bearer token."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"
