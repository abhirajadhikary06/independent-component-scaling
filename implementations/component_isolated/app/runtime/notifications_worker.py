"""Notifications component worker – exposes only /notifications/* endpoints."""

from implementations.component_isolated.app.runtime.common import create_worker_app


def _mount(app):
    from implementations.component_isolated.app.modules.notifications.router import router
    app.include_router(router)


app = create_worker_app("notifications", _mount)
