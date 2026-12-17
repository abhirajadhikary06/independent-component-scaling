"""Notifications microservice – independent FastAPI application (I/O-bound)."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Request, Response, status
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db import get_db, check_db_health, create_tables
from shared.schemas.notifications import NotificationCreate, NotificationResponse
from shared.services import notifications_service

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger("ms.notifications")

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status", "service"])
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency", ["method", "endpoint", "service"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting notifications microservice v%s", settings.app_version)
    create_tables()
    yield


app = FastAPI(title="ICS Notifications Service", version=settings.app_version, lifespan=lifespan)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code, "notifications").inc()
    REQUEST_LATENCY.labels(request.method, request.url.path, "notifications").observe(elapsed)
    return response


@app.post("/notifications", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def create_notification(data: NotificationCreate, db: Session = Depends(get_db)):
    try:
        return notifications_service.create_and_deliver(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/notifications/{notification_id}", response_model=NotificationResponse)
def get_notification(notification_id: int, db: Session = Depends(get_db)):
    n = notifications_service.get_notification(db, notification_id)
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    return n


@app.get("/health")
def health():
    db_ok = check_db_health()
    return {
        "status": "healthy" if db_ok else "degraded",
        "architecture": "microservices",
        "service": "notifications",
        "version": settings.app_version,
        "database": "up" if db_ok else "down",
    }


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
