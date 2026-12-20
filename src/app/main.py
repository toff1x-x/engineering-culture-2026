"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

import time
import uuid

from fastapi import FastAPI, HTTPException, Request

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import level_for, logger, metrics, request_id_var
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

logger.info(
    "service.start",
    extra={"app_name": settings.app_name, "env": settings.app_env, "version": __version__},
)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Один рядок JSON на кожен запит, лічильники і заголовок X-Request-ID."""
    request_id = uuid.uuid4().hex[:8]
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    fields = {"method": request.method, "path": request.url.path}
    try:
        try:
            response = await call_next(request)
        except Exception as error:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            metrics.observe(500, duration_ms)
            logger.error(
                "request",
                extra={
                    **fields,
                    "status": 500,
                    "duration_ms": duration_ms,
                    "error": type(error).__name__,
                },
            )
            raise
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.observe(response.status_code, duration_ms)
        logger.log(
            level_for(response.status_code),
            "request",
            extra={**fields, "status": response.status_code, "duration_ms": duration_ms},
        )
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        request_id_var.reset(token)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def read_metrics() -> dict:
    """Лічильники з моменту старту процесу: скільки запитів, скільки 5xx, коди і p95."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str | None = None
) -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    needle = (q or "").strip().casefold()
    if needle:
        items = [item for item in items if needle in item.title.casefold()]
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    logger.info("item.created", extra={"item_id": item.id})
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Заявку не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Заявку не знайдено")
