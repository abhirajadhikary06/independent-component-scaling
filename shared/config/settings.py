"""
Shared application settings for all architectural implementations.

Environment-driven configuration keeps deployment identical across
monolith, component-isolated, and microservices variants.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "independent-component-scaling"
    app_version: str = "1.0.0"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Component role (used by component-isolated workers)
    app_role: Literal["all", "auth", "payments", "reporting", "notifications"] = "all"

    # Database
    database_url: str = Field(
        default="postgresql+psycopg://ics:ics_secret@postgres:5432/ics_db",
        description="SQLAlchemy URL (psycopg driver)",
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_timeout: int = 30
    db_echo: bool = False

    # Security / Auth simulation
    jwt_secret: str = "research-only-secret-change-in-real-deployments"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    password_hash_rounds: int = 12

    # Reporting workload intensity (deterministic CPU work)
    reporting_base_iterations: int = 50_000
    reporting_intensity_factor: float = 1.0

    # Notification simulation
    notification_base_delay_ms: int = 20
    notification_jitter_ms: int = 10

    # Prometheus
    metrics_enabled: bool = True

    # Service discovery (microservices / component-isolated routing)
    auth_service_url: str = "http://auth:8000"
    payments_service_url: str = "http://payments:8000"
    reporting_service_url: str = "http://reporting:8000"
    notifications_service_url: str = "http://notifications:8000"

    # HTTP client timeouts
    http_timeout_seconds: float = 10.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
