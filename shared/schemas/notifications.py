"""Pydantic schemas for notifications component."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class NotificationCreate(BaseModel):
    user_id: int
    channel: str = Field(default="email", pattern="^(email|sms|push)$")
    subject: str = Field(max_length=255)
    body: str = Field(max_length=10_000)


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    channel: str
    subject: str
    body: str
    status: str
    delivery_attempts: int
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
