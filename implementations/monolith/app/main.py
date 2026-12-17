"""
Traditional Monolith – single FastAPI process hosting all four components.
Scaling this application scales every component together.
"""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from shared.config import get_settings
from shared.db import check_db_health, init_database
from implementations.monolith.app.modules.auth.router import router as auth_router
from implementations.monolith.app.modules.payments.router import router as payments_router
from implementations.monolith.app.modules.reporting.router import router as reporting_router
from implementations.monolith.app.modules.notifications.router import router as notifications_router

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger("monolith")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting traditional monolith v%s", settings.app_version)
    init_database(seed=True)
    yield
    logger.info("Shutting down traditional monolith")


app = FastAPI(
    title="ICS Traditional Monolith",
    version=settings.app_version,
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(payments_router)
app.include_router(reporting_router)
app.include_router(notifications_router)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    endpoint = request.url.path
    REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
    return response


@app.get("/health")
def health():
    db_ok = check_db_health()
    return {
        "status": "healthy" if db_ok else "degraded",
        "architecture": "monolith",
        "version": settings.app_version,
        "database": "up" if db_ok else "down",
    }


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
