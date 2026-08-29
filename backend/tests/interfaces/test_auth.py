"""Auth endpoint integration tests."""

from fastapi.testclient import TestClient

# Minimal valid 1x1 PNG (67 bytes).
_PNG_1X1 = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
)


def _signup(client: TestClient, email: str = "student@example.com") -> dict:
    """Register a user and return the signup JSON body."""
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "securepass1",
            "display_name": "Student",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_sign_up_login_me_and_log_out(client: TestClient) -> None:
    """Full public auth cycle: signup → me → login → logout → me rejected."""
    body = _signup(client)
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
        "avatar_url": None,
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


def test_patch_me_updates_display_name(client: TestClient) -> None:
    """PATCH /auth/me updates display_name and returns the full profile."""
    body = _signup(client, email="patch@example.com")
    token = body["access_token"]

    updated = client.patch(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"display_name": "Patched Name"},
    )
    assert updated.status_code == 200
    assert updated.json() == {
        "id": body["user_id"],
        "email": "patch@example.com",
        "display_name": "Patched Name",
        "avatar_url": None,
    }


def test_patch_me_rejects_email_in_body(client: TestClient) -> None:
    """PATCH /auth/me must reject email (immutable) with VALIDATION_ERROR."""
    body = _signup(client, email="email-locked@example.com")
    token = body["access_token"]

    response = client.patch(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"display_name": "New", "email": "other@example.com"},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_upload_and_delete_avatar(client: TestClient) -> None:
    """Upload a small PNG avatar, serve it, then delete it."""
    body = _signup(client, email="avatar@example.com")
    token = body["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    upload = client.post(
        "/api/v1/auth/me/avatar",
        headers=headers,
        files={"file": ("avatar.png", _PNG_1X1, "image/png")},
    )
    assert upload.status_code == 200
    payload = upload.json()
    assert payload["id"] == body["user_id"]
    assert payload["avatar_url"] == f"/api/v1/media/avatars/{body['user_id']}.png"

    media = client.get(payload["avatar_url"])
    assert media.status_code == 200
    assert media.content.startswith(b"\x89PNG")

    deleted = client.delete("/api/v1/auth/me/avatar", headers=headers)
    assert deleted.status_code == 200
    assert deleted.json()["avatar_url"] is None

    missing = client.get(payload["avatar_url"])
    assert missing.status_code == 404
