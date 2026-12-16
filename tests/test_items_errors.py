from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_ticket_gives_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_ticket_with_empty_title_is_rejected_with_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_ticket_with_unknown_status_is_rejected_with_422():
    storage.clear()

    response = client.post("/items", json={"title": "Не працює принтер", "status": "closed"})

    assert response.status_code == 422
