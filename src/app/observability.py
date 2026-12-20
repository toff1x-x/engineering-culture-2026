"""Структуровані логи і лічильники запитів у пам'яті процесу.

Один рядок JSON на подію: час у UTC з поясом, рівень, назва події і поля,
передані через `extra`. `request_id` поточного запиту береться з контексту,
тому ним позначені і події всередині ендпойнта, наприклад `item.created`.
"""

import json
import logging
import sys
import threading
from collections import deque
from contextvars import ContextVar
from datetime import UTC, datetime

LOGGER_NAME = "app"
# Скільки останніх тривалостей тримати для p95: пам'ять не росте без межі.
DURATION_WINDOW = 10_000

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)

_RESERVED = set(vars(logging.makeLogRecord({}))) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    """Перетворює запис logging на один рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        request_id = request_id_var.get()
        if request_id is not None:
            payload["request_id"] = request_id
        for key, value in vars(record).items():
            if key not in _RESERVED and key not in payload:
                payload[key] = value
        return json.dumps(payload, ensure_ascii=False, default=str)


def get_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


def level_for(status: int) -> int:
    """info до 400, warning від 400, error від 500."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


def percentile(values: list[float], share: float) -> float:
    """Той самий спосіб, що й у tools/load.py, щоб числа сходились."""
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(share * (len(ordered) - 1))))
    return ordered[index]


class Metrics:
    """Лічильники з моменту старту процесу. Після перезапуску з нуля."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: dict[str, int] = {}
        self.durations: deque[float] = deque(maxlen=DURATION_WINDOW)

    def observe(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            key = str(status)
            self.status_codes[key] = self.status_codes.get(key, 0) + 1
            self.durations.append(duration_ms)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": dict(sorted(self.status_codes.items())),
                "duration_ms_p95": round(percentile(list(self.durations), 0.95), 2),
            }


logger = get_logger()
metrics = Metrics()
