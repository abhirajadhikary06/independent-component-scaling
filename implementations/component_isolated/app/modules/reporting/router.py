"""Reporting HTTP routes for component-isolated reporting worker."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from shared.db import get_db
from shared.schemas.reporting import ReportGenerate, ReportResponse
from shared.services import reporting_service

router = APIRouter(prefix="/reports", tags=["reporting"])


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def generate_report(data: ReportGenerate, db: Session = Depends(get_db)):
    try:
        return reporting_service.generate_report(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = reporting_service.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return report
