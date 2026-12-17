"""
Notifications business logic – simulated I/O-bound delivery.

Uses a short, configurable sleep to emulate network latency without
sending real messages.
"""

import asyncio
import random
import time
from typing import Optional

from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.models import Notification, User
from shared.schemas.notifications import NotificationCreate, NotificationResponse

settings = get_settings()


def _simulate_delivery_delay() -> float:
    base = settings.notification_base_delay_ms / 1000.0
    jitter = random.uniform(0, settings.notification_jitter_ms / 1000.0)
    return base + jitter


def create_and_deliver(db: Session, data: NotificationCreate) -> NotificationResponse:
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise ValueError(f"User {data.user_id} not found")

    notification = Notification(
        user_id=data.user_id,
        channel=data.channel,
        subject=data.subject,
        body=data.body,
        status="pending",
        delivery_attempts=0,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    # Simulate I/O-bound delivery
    delay = _simulate_delivery_delay()
    time.sleep(delay)

    notification.delivery_attempts = 1
    # Deterministic success for research reproducibility (fail rate 0)
    notification.status = "delivered"
    db.commit()
    db.refresh(notification)
    return NotificationResponse.model_validate(notification)


def get_notification(db: Session, notification_id: int) -> Optional[NotificationResponse]:
    n = db.query(Notification).filter(Notification.id == notification_id).first()
    if not n:
        return None
    return NotificationResponse.model_validate(n)
