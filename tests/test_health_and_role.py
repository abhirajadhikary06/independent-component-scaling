"""Tests for health endpoints and component-role isolation (import-level)."""

from __future__ import annotations

import os

import pytest


def test_settings_role_default():
    from shared.config import get_settings
    get_settings.cache_clear()
    s = get_settings()
    assert s.app_version
    assert s.database_url


def test_component_isolated_role_modules_importable():
    """Ensure each worker module can be imported and exposes an app."""
    from implementations.component_isolated.app.runtime import auth_worker
    assert hasattr(auth_worker, "app")

    from implementations.component_isolated.app.runtime import payments_worker
    assert hasattr(payments_worker, "app")

    from implementations.component_isolated.app.runtime import reporting_worker
    assert hasattr(reporting_worker, "app")

    from implementations.component_isolated.app.runtime import notifications_worker
    assert hasattr(notifications_worker, "app")


def test_auth_worker_routes_only_auth():
    from implementations.component_isolated.app.runtime.auth_worker import app
    paths = set(app.openapi()["paths"].keys())
    assert any(p.startswith("/auth") for p in paths)
    assert not any(p.startswith("/payments") for p in paths)
    assert not any(p.startswith("/reports") for p in paths)
    assert not any(p.startswith("/notifications") for p in paths)
    assert "/health" in paths
    assert "/metrics" in paths


def test_reporting_worker_routes_only_reporting():
    from implementations.component_isolated.app.runtime.reporting_worker import app
    paths = set(app.openapi()["paths"].keys())
    assert any(p.startswith("/reports") for p in paths)
    assert not any(p.startswith("/auth") for p in paths)
    assert not any(p.startswith("/payments") for p in paths)
