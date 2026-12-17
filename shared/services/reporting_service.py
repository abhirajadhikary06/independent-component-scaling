"""
Reporting business logic – deterministic CPU-intensive workload.

Intensity controls the number of hash iterations performed so that
experiments can dial computational cost without non-deterministic loops.
"""

import hashlib
import time
from typing import Any, Optional

from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.models import Report, User
from shared.schemas.reporting import ReportGenerate, ReportResponse

settings = get_settings()


def _deterministic_compute(seed: str, intensity: int) -> dict[str, Any]:
    """
    Perform a fixed amount of CPU work proportional to intensity.

    Uses iterative SHA-256 hashing so the work is deterministic given
    the same seed and intensity, and measurable via wall-clock time.
    """
    iterations = int(
        settings.reporting_base_iterations
        * settings.reporting_intensity_factor
        * max(1, intensity)
    )
    digest = seed.encode("utf-8")
    for i in range(iterations):
        digest = hashlib.sha256(digest + str(i).encode()).digest()

    # Lightweight aggregation result derived from the final digest
    final_hex = digest.hex()
    return {
        "hash": final_hex[:32],
        "iterations": iterations,
        "intensity": intensity,
        "checksum": sum(digest) % 10_000,
    }


def generate_report(db: Session, data: ReportGenerate) -> ReportResponse:
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise ValueError(f"User {data.user_id} not found")

    report = Report(
        user_id=data.user_id,
        report_type=data.report_type,
        status="processing",
        intensity=data.intensity,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    start = time.perf_counter()
    try:
        seed = f"{report.id}:{data.user_id}:{data.report_type}:{data.intensity}"
        result = _deterministic_compute(seed, data.intensity)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        report.result = result
        report.compute_ms = elapsed_ms
        report.status = "completed"
    except Exception as exc:  # pragma: no cover – defensive
        report.status = "failed"
        report.error_message = str(exc)
        report.compute_ms = int((time.perf_counter() - start) * 1000)

    db.commit()
    db.refresh(report)
    return ReportResponse.model_validate(report)


def get_report(db: Session, report_id: int) -> Optional[ReportResponse]:
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        return None
    return ReportResponse.model_validate(report)
