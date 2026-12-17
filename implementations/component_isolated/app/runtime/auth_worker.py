"""Auth component worker – exposes only /auth/* endpoints."""

from implementations.component_isolated.app.runtime.common import create_worker_app


def _mount(app):
    from implementations.component_isolated.app.modules.auth.router import router
    app.include_router(router)


app = create_worker_app("auth", _mount)
