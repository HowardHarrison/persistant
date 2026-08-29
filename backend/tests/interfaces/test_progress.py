"""Progress endpoint integration tests (memory persistence)."""

from datetime import UTC, datetime

from fastapi.testclient import TestClient


def _token(client: TestClient) -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "progress@example.com",
            "password": "securepass1",
            "display_name": "Progress User",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_progress_hub_and_calendar_crud(client: TestClient) -> None:
    """Hub counts update after creating a calendar activity."""
    token = _token(client)
    headers = {"Authorization": f"Bearer {token}"}

    hub = client.get("/api/v1/progress", headers=headers)
    assert hub.status_code == 200
    assert hub.json()["activity_count_month"] == 0

    starts = datetime(2026, 8, 15, 9, 0, tzinfo=UTC).isoformat().replace("+00:00", "Z")
    created = client.post(
        "/api/v1/progress/calendar/activities",
        headers=headers,
        json={"title": "Focus block", "starts_at": starts, "notes": "Deep work"},
    )
    assert created.status_code == 201
    activity_id = created.json()["id"]

    month = client.get(
        "/api/v1/progress/calendar",
        headers=headers,
        params={"year": 2026, "month": 8},
    )
    assert month.status_code == 200
    body = month.json()
    assert body["year"] == 2026
    assert body["month"] == 8
    assert len(body["days"]) == 31
    assert any(day["date"] == "2026-08-15" and day["activity_count"] == 1 for day in body["days"])
    assert len(body["activities"]) == 1

    deleted = client.delete(
        f"/api/v1/progress/calendar/activities/{activity_id}",
        headers=headers,
    )
    assert deleted.status_code == 204


def test_habits_check_in_and_journal(client: TestClient) -> None:
    """Habits check-in is idempotent; journal CRUD works."""
    token = _token(client)
    headers = {"Authorization": f"Bearer {token}"}

    habit = client.post(
        "/api/v1/progress/habits",
        headers=headers,
        json={"name": "Morning walk"},
    )
    assert habit.status_code == 201
    habit_id = habit.json()["id"]

    check = client.post(
        f"/api/v1/progress/habits/{habit_id}/check-in",
        headers=headers,
    )
    assert check.status_code == 204
    assert (
        client.post(
            f"/api/v1/progress/habits/{habit_id}/check-in",
            headers=headers,
        ).status_code
        == 204
    )

    listed = client.get("/api/v1/progress/habits", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["habits"][0]["checked_in_today"] is True

    entry = client.post(
        "/api/v1/progress/journal",
        headers=headers,
        json={
            "title": "Evening thoughts",
            "body": "Felt calm after studying.",
            "entry_date": "2026-08-29",
        },
    )
    assert entry.status_code == 201
    entry_id = entry.json()["id"]

    journal = client.get("/api/v1/progress/journal", headers=headers)
    assert journal.status_code == 200
    assert len(journal.json()["entries"]) == 1

    assert (
        client.delete(
            f"/api/v1/progress/journal/{entry_id}",
            headers=headers,
        ).status_code
        == 204
    )
