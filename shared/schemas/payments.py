"""Pydantic schemas for payments component."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class PaymentCreate(BaseModel):
    user_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    description: Optional[str] = None


class PaymentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(pending|processing|completed|failed|refunded)$")


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    amount: Decimal
    currency: str
    status: str
    description: Optional[str] = None
    external_ref: Optional[str] = None
    created_at: datetime
    updated_at: datetime
