"""Payments component worker – exposes only /payments/* endpoints."""

from implementations.component_isolated.app.runtime.common import create_worker_app


def _mount(app):
    from implementations.component_isolated.app.modules.payments.router import router
    app.include_router(router)


app = create_worker_app("payments", _mount)
