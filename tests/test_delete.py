from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_ticket_disappears_from_list():
    storage.clear()
    ticket_id = client.post("/items", json={"title": "Дубль заявки"}).json()["id"]

    response = client.delete(f"/items/{ticket_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []


def test_deleting_same_ticket_twice_gives_404():
    storage.clear()
    ticket_id = client.post("/items", json={"title": "Дубль заявки"}).json()["id"]
    client.delete(f"/items/{ticket_id}")

    response = client.delete(f"/items/{ticket_id}")

    assert response.status_code == 404
