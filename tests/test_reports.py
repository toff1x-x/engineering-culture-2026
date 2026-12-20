import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.reports import build_csv
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_build_csv_has_row_for_every_item():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий, з комою"})
    items = storage.list_all()
    assert len(items) == 2

    rows = list(csv.reader(io.StringIO(build_csv(items))))

    assert rows[0] == ["id", "title", "status", "created_at"]
    assert [row[1] for row in rows[1:]] == ["Перший", "Другий, з комою"]


def test_export_returns_created_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert "Заявка, з комою" in response.text
    assert (tmp_path / "exports" / "items.csv").exists()


def test_export_rejects_path_outside_export_dir(tmp_path, monkeypatch):
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    storage.clear()

    for name in ("../escape.csv", str(tmp_path / "absolute.csv"), "../../escape.csv"):
        response = client.get("/reports/export.csv", params={"filename": name})
        assert response.status_code == 400

    assert not (tmp_path / "escape.csv").exists()
    assert not (tmp_path / "absolute.csv").exists()
    assert list(tmp_path.iterdir()) == [work]
