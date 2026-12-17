"""Auth component worker – exposes only /auth/* endpoints."""

from shared.config import get_settings
from implementations.component-isolated.app.runtime.common import create_worker_app

# Note: Python package path uses underscore; filesystem has hyphen in parent.
# We import routers via a path that works under PYTHONPATH=/app

settings = get_settings()


def _mount(app):
    from implementations.component_isolated_modules.auth.router import router
    app.include_router(router)


# Alias package name: we will copy modules under a valid package name in Dockerfile
app = None  # placeholder – real app built below after package alias

if __name__ == "__main__" or True:
    # Build app at import time so uvicorn can load it
    pass
