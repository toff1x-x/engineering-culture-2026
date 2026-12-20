import json
import logging

from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, level_for

client = TestClient(app, raise_server_exceptions=False)


def test_response_has_request_id_header():
    first = client.get("/health").headers.get("X-Request-ID")
    second = client.get("/health").headers.get("X-Request-ID")

    assert first
    assert second
    assert first != second


def test_metrics_count_every_request_with_status_codes():
    before = client.get("/metrics").json()

    client.get("/items/987654")
    client.post("/items", json={"title": ""})
    client.get("/health")

    after = client.get("/metrics").json()
    assert after["requests_total"] - before["requests_total"] == 4
    assert after["status_codes"].get("404", 0) - before["status_codes"].get("404", 0) == 1
    assert after["status_codes"].get("422", 0) - before["status_codes"].get("422", 0) == 1
    assert after["errors_total"] == before["errors_total"]
    assert "duration_ms_p95" in after


def test_crash_inside_endpoint_is_counted_as_500():
    def boom():
        raise RuntimeError("тестове падіння")

    app.add_api_route("/test-boom", boom)
    try:
        before = client.get("/metrics").json()
        response = client.get("/test-boom")
        after = client.get("/metrics").json()
    finally:
        app.router.routes = [r for r in app.router.routes if getattr(r, "path", "") != "/test-boom"]

    assert response.status_code == 500
    assert after["errors_total"] - before["errors_total"] == 1


def test_level_depends_on_status():
    assert level_for(200) == logging.INFO
    assert level_for(404) == logging.WARNING
    assert level_for(500) == logging.ERROR


def test_formatter_writes_one_json_line_with_utc_time():
    record = logging.makeLogRecord(
        {"msg": "request", "levelno": logging.WARNING, "levelname": "WARNING", "status": 404}
    )

    line = JsonFormatter().format(record)

    payload = json.loads(line)
    assert "\n" not in line
    assert payload["event"] == "request"
    assert payload["level"] == "warning"
    assert payload["status"] == 404
    assert payload["ts"].endswith("+00:00")
