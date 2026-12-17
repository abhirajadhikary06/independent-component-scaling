"""
Component-isolated modular monolith entry point.

The same Docker image runs different worker roles selected by APP_ROLE:
  auth | payments | reporting | notifications
"""

import os
import sys

ROLE = os.environ.get("APP_ROLE", "auth").lower()

ROLE_MAP = {
    "auth": "implementations.component_isolated.app.runtime.auth_worker:app",
    "payments": "implementations.component_isolated.app.runtime.payments_worker:app",
    "reporting": "implementations.component_isolated.app.runtime.reporting_worker:app",
    "notifications": "implementations.component_isolated.app.runtime.notifications_worker:app",
}

if ROLE not in ROLE_MAP:
    print(f"Unknown APP_ROLE={ROLE}. Choose from: {list(ROLE_MAP)}", file=sys.stderr)
    sys.exit(1)

# Re-export the selected app for uvicorn target
module_path, attr = ROLE_MAP[ROLE].rsplit(":", 1)
import importlib
mod = importlib.import_module(module_path)
app = getattr(mod, attr)
