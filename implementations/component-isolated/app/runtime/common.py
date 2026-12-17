"""
Common FastAPI factory for component-isolated workers.

Each worker process loads the same codebase but only mounts the router
corresponding to its APP_ROLE. Health and metrics are always available.
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from shared.config import get_settings
from shared.db import check_db_health, init_database

settings = get_settings()

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status", "role"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint", "role"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


def create_worker_app(role: str, include_router: Callable) -> FastAPI:
    """Build a FastAPI app that only exposes the given component router."""

    logging.basicConfig(level=settings.log_level)
    logger = logging.getLogger(f"worker.{role}")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("Starting component-isolated worker role=%s v%s", role, settings.app_version)
        # Only the first worker should seed; subsequent ones just ensure tables exist.
        # create_tables is idempotent.
        from shared.db import create_tables
        create_tables()
        yield
        logger.info("Shutting down worker role=%s", role)

    app = FastAPI(
        title=f"ICS Component Worker ({role})",
        version=settings.app_version,
        lifespan=lifespan,
    )

    include_router(app)

    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = time.perf_counter() - start
        endpoint = request.url.path
        REQUEST_COUNT.labels(request.method, endpoint, response.status_code, role).inc()
        REQUEST_LATENCY.labels(request.method, endpoint, role).observe(elapsed)
        return response

    @app.get("/health")
    def health():
        db_ok = check_db_health()
        return {
            "status": "healthy" if db_ok else "degraded",
            "architecture": "component-isolated",
            "role": role,
            "version": settings.app_version,
            "database": "up" if db_ok else "down",
        }

    @app.get("/metrics")
    def metrics():
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    return app
