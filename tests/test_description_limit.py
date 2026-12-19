from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)

LIMIT = 2000


def test_create_rejects_too_long_description():
    storage.clear()
    body = {"title": "Заявка", "description": "x" * (LIMIT + 1)}

    response = client.post("/items", json=body)

    assert response.status_code == 422
    assert storage.list_all() == []


def test_create_accepts_description_at_limit():
    storage.clear()
    body = {"title": "Заявка", "description": "x" * LIMIT}

    response = client.post("/items", json=body)

    assert response.status_code == 201


def test_update_rejects_too_long_description():
    storage.clear()
    item_id = client.post("/items", json={"title": "Заявка"}).json()["id"]
    body = {"description": "x" * (LIMIT + 1)}

    response = client.patch(f"/items/{item_id}", json=body)

    assert response.status_code == 422
    assert client.get(f"/items/{item_id}").json()["description"] == ""
