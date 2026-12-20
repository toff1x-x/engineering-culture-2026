"""Пошук за текстом у назві: GET /items?q=..."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _titles(url: str) -> list[str]:
    return [item["title"] for item in client.get(url).json()]


def _seed() -> None:
    storage.clear()
    client.post("/items", json={"title": "Не працює ПРИНТЕР в 204", "status": "new"})
    client.post("/items", json={"title": "Принтер зажовує папір", "status": "done"})
    client.post("/items", json={"title": "Немає доступу до Wi-Fi", "status": "new"})


def test_search_ignores_case():
    _seed()

    assert _titles("/items?q=пРиНтЕр") == ["Не працює ПРИНТЕР в 204", "Принтер зажовує папір"]


def test_search_works_with_status_filter():
    _seed()

    assert _titles("/items?q=принтер&status=done") == ["Принтер зажовує папір"]


def test_empty_query_returns_everything():
    _seed()

    assert len(_titles("/items?q=")) == 3
    assert len(_titles("/items?q=%20%20")) == 3


def test_search_without_match_returns_empty_list():
    _seed()

    response = client.get("/items?q=проектор")

    assert response.status_code == 200
    assert response.json() == []
