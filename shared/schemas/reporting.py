"""Pydantic schemas for reporting component."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, ConfigDict


class ReportGenerate(BaseModel):
    user_id: int
    report_type: str = Field(default="summary", max_length=64)
    intensity: int = Field(default=1, ge=1, le=20, description="CPU intensity multiplier")


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    report_type: str
    status: str
    intensity: int
    result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None
    compute_ms: Optional[int] = None
    created_at: datetime
    updated_at: datetime
