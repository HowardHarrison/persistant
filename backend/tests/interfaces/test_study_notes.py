"""Study notes API integration tests."""

from fastapi.testclient import TestClient


def _token(client: TestClient) -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "study@example.com",
            "password": "securepass1",
            "display_name": "Student",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_study_notes_crud_and_search(client: TestClient) -> None:
    """Create note with blocks, search, update, delete."""
    token = _token(client)
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/api/v1/study-notes",
        headers=headers,
        json={
            "title": "Python lists",
            "subject": "Python",
            "blocks": [
                {"type": "heading", "text": "Basics"},
                {"type": "paragraph", "text": "Lists are ordered collections."},
                {"type": "bullets", "items": ["append", "extend"]},
                {"type": "code", "language": "python", "text": "xs = []"},
            ],
        },
    )
    assert created.status_code == 201
    note_id = created.json()["id"]
    assert len(created.json()["blocks"]) == 4

    listed = client.get("/api/v1/study-notes", headers=headers, params={"q": "append"})
    assert listed.status_code == 200
    assert len(listed.json()["notes"]) == 1
    assert listed.json()["notes"][0]["subject"] == "Python"

    updated = client.patch(
        f"/api/v1/study-notes/{note_id}",
        headers=headers,
        json={"title": "Python list methods"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Python list methods"

    deleted = client.delete(f"/api/v1/study-notes/{note_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get("/api/v1/study-notes", headers=headers).json()["notes"] == []
