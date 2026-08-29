"""AI credential settings endpoint tests (memory persistence)."""

from fastapi.testclient import TestClient


def _signup(client: TestClient) -> str:
    """Create a user and return the access token."""
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "ai-user@example.com",
            "password": "securepass1",
            "display_name": "AI User",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_ai_credential_lifecycle(client: TestClient) -> None:
    """Save → status with hint → delete → not configured."""
    token = _signup(client)
    headers = {"Authorization": f"Bearer {token}"}

    empty = client.get("/api/v1/settings/ai-credential", headers=headers)
    assert empty.status_code == 200
    assert empty.json() == {
        "configured": False,
        "provider": None,
        "key_hint": None,
    }

    save = client.put(
        "/api/v1/settings/ai-credential",
        headers=headers,
        json={"provider": "openai", "api_key": "sk-test-secret-key-1234"},
    )
    assert save.status_code == 204

    status = client.get("/api/v1/settings/ai-credential", headers=headers)
    assert status.status_code == 200
    body = status.json()
    assert body["configured"] is True
    assert body["provider"] == "openai"
    assert body["key_hint"] == "sk-...1234"
    assert "sk-test-secret" not in body["key_hint"]

    delete = client.delete("/api/v1/settings/ai-credential", headers=headers)
    assert delete.status_code == 204

    after = client.get("/api/v1/settings/ai-credential", headers=headers)
    assert after.json()["configured"] is False


def test_ai_credential_requires_auth(client: TestClient) -> None:
    """Unauthenticated settings access should return 401."""
    response = client.get("/api/v1/settings/ai-credential")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"
