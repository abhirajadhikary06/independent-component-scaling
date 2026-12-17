"""Payments microservice – independent FastAPI application."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Request, Response, status
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db import get_db, check_db_health, create_tables
from shared.schemas.payments import PaymentCreate, PaymentStatusUpdate, PaymentResponse
from shared.services import payments_service

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger("ms.payments")

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status", "service"])
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency", ["method", "endpoint", "service"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting payments microservice v%s", settings.app_version)
    create_tables()
    yield


app = FastAPI(title="ICS Payments Service", version=settings.app_version, lifespan=lifespan)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code, "payments").inc()
    REQUEST_LATENCY.labels(request.method, request.url.path, "payments").observe(elapsed)
    return response


@app.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(data: PaymentCreate, db: Session = Depends(get_db)):
    try:
        return payments_service.create_payment(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = payments_service.get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


@app.patch("/payments/{payment_id}/status", response_model=PaymentResponse)
def update_status(payment_id: int, data: PaymentStatusUpdate, db: Session = Depends(get_db)):
    try:
        return payments_service.update_payment_status(db, payment_id, data)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/health")
def health():
    db_ok = check_db_health()
    return {
        "status": "healthy" if db_ok else "degraded",
        "architecture": "microservices",
        "service": "payments",
        "version": settings.app_version,
        "database": "up" if db_ok else "down",
    }


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
