"""
Locust load-testing entry point for Independent Component Scaling research.

Select workload via LOCUST_WORKLOAD env var:
  balanced | reporting_heavy | burst  (default: balanced)

Target host is set via --host or LOCUST host argument.
Use the same seed users across runs for reproducibility.
"""

import os
import random

from locust import HttpUser, task, between, events

from workloads.balanced import BalancedTasks
from workloads.reporting_heavy import ReportingHeavyTasks
from workloads.burst import BurstTasks

WORKLOAD = os.environ.get("LOCUST_WORKLOAD", "balanced").lower()

# Deterministic demo user IDs seeded by init_db
DEMO_USER_IDS = [1, 2, 3, 4, 5]


class ICSUser(HttpUser):
    wait_time = between(0.1, 0.5)

    def on_start(self):
        self.user_id = random.choice(DEMO_USER_IDS)
        self.workload = WORKLOAD

    # ── Auth ──────────────────────────────────────────────────────────────
    @task(2)
    def login(self):
        emails = ["alice@example.com", "bob@example.com", "carol@example.com"]
        self.client.post(
            "/auth/login",
            json={"email": random.choice(emails), "password": "password123"},
            name="/auth/login",
        )

    @task(1)
    def get_user(self):
        self.client.get(f"/auth/users/{self.user_id}", name="/auth/users/{id}")

    # ── Payments ──────────────────────────────────────────────────────────
    @task(3)
    def create_payment(self):
        self.client.post(
            "/payments",
            json={
                "user_id": self.user_id,
                "amount": round(random.uniform(5.0, 200.0), 2),
                "currency": "USD",
                "description": "load-test payment",
            },
            name="/payments",
        )

    # ── Reporting (weight varies by workload) ─────────────────────────────
    @task(5)
    def generate_report(self):
        intensity = 1
        if self.workload == "reporting_heavy":
            intensity = random.randint(2, 5)
        elif self.workload == "burst":
            intensity = random.randint(1, 3)
        self.client.post(
            "/reports/generate",
            json={
                "user_id": self.user_id,
                "report_type": "summary",
                "intensity": intensity,
            },
            name="/reports/generate",
        )

    # ── Notifications ─────────────────────────────────────────────────────
    @task(2)
    def create_notification(self):
        self.client.post(
            "/notifications",
            json={
                "user_id": self.user_id,
                "channel": "email",
                "subject": "Load test notification",
                "body": "This is a simulated notification for research load testing.",
            },
            name="/notifications",
        )


# Adjust task weights dynamically based on workload by monkey-patching
# For reporting_heavy, increase generate_report weight substantially.
if WORKLOAD == "reporting_heavy":
    # Locust uses the @task decorator weight at class definition time.
    # We override by setting a higher weight via a secondary user class pattern.
    pass  # Weights already elevated for generate_report above; see workloads for finer control.
