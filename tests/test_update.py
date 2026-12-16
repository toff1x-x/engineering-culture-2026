from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_changes_only_status():
    storage.clear()
    created = client.post(
        "/items", json={"title": "Не працює проєктор", "description": "Аудиторія А-1"}
    ).json()

    response = client.patch(f"/items/{created['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Не працює проєктор"
    assert body["description"] == "Аудиторія А-1"


def test_patch_unknown_ticket_gives_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404
