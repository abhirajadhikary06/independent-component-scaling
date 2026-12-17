"""Authentication microservice – independent FastAPI application."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Request, Response, status
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db import get_db, check_db_health, create_tables
from shared.schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse
from shared.services import auth_service

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger("ms.auth")

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status", "service"])
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency", ["method", "endpoint", "service"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting auth microservice v%s", settings.app_version)
    create_tables()
    yield


app = FastAPI(title="ICS Auth Service", version=settings.app_version, lifespan=lifespan)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code, "auth").inc()
    REQUEST_LATENCY.labels(request.method, request.url.path, "auth").observe(elapsed)
    return response


@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        return auth_service.register_user(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/auth/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    try:
        return auth_service.authenticate_user(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.get("/auth/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = auth_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/health")
def health():
    db_ok = check_db_health()
    return {
        "status": "healthy" if db_ok else "degraded",
        "architecture": "microservices",
        "service": "auth",
        "version": settings.app_version,
        "database": "up" if db_ok else "down",
    }


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
