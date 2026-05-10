from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from contextlib import asynccontextmanager
import time

from routes.chat import router as router_chat
from routes.user import router as router_user
from routes.tasks import router as router_tasks
from routes.telemetry import router as router_telemetry
from config import FRONTEND_ORIGIN
from database import db
from models import UserModel, SessionsModel, TelemetryEventModel

from observability.metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION,
    get_metrics,
)
from observability.telemetry import init_tracing


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.create_tables()
    print("Tables created")
    yield


app = FastAPI(
    version="0.1", description="VibeCode Jam: собеседование будущего", lifespan=lifespan
)

# Init OpenTelemetry tracing
init_tracing(app)


@app.middleware("http")
async def metrics_and_logging(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    # Record metrics (skip /metrics to avoid recursion)
    if request.url.path != '/metrics':
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        HTTP_REQUEST_DURATION.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(duration)

    # Logging
    try:
        print(
            f"{request.method} {request.url.path} -> {response.status_code} ({duration*1000:.1f} ms)"
        )
    except Exception:
        pass
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_credentials=True,
    allow_headers=["*"],
)

app.include_router(router_user)
app.include_router(router_chat)
app.include_router(router_tasks)
app.include_router(router_telemetry)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(get_metrics(), media_type="text/plain")


@app.get("/migrations")
def migrations_note():
    """
    Предупреждение: миграций нет, таблицы создаются с нуля.
    При изменениях схемы требуется пересоздание БД или добавить Alembic.
    """
    return {"note": "No migrations. Recreate DB or add Alembic when schema changes."}
