from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime

from app.db import get_db
from app.models.models import Report, CoffeeSale, User
from app.schemas.schemas import ReportCreate, ReportOut
from app.auth.dependencies import get_current_user

router = APIRouter(tags=["Reports"],dependencies=[Depends(get_current_user)])


# ───────────────────────── LIST ─────────────────────────
@router.get("/", response_model=List[ReportOut])
def list_reports(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return (
        db.query(Report)
        .order_by(Report.report_id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# ───────────────────────── GET ONE ─────────────────────────
@router.get("/{report_id}", response_model=ReportOut)
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.report_id == report_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return report


# ───────────────────────── CREATE MANUAL ─────────────────────────
@router.post("/", response_model=ReportOut, status_code=201)
def create_report(report: ReportCreate, db: Session = Depends(get_db)):

    # 🔥 validation FK generated_by
    user = db.query(User).filter(User.user_id == report.generated_by).first()

    if not user:
        raise HTTPException(
            status_code=400,
            detail="Invalid generated_by user"
        )

    try:
        db_report = Report(
            **report.model_dump(),
            created_at=datetime.utcnow()
        )

        db.add(db_report)
        db.commit()
        db.refresh(db_report)

        return db_report

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ───────────────────────── AUTO GENERATE ─────────────────────────
@router.post("/generate/{period}", response_model=ReportOut)
def generate_report(
    period: str,
    generated_by: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    # total sales for period
    total = (
        db.query(func.sum(CoffeeSale.amount))
        .filter(CoffeeSale.month_name == period)
        .scalar()
        or 0
    )

    # validate user if provided
    if generated_by:
        user = db.query(User).filter(User.user_id == generated_by).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

    db_report = Report(
        period=period,
        total_sales=total,
        generated_by=generated_by,
        created_at=datetime.utcnow(),
        notes=f"Auto-generated report for {period}",
    )

    db.add(db_report)
    db.commit()
    db.refresh(db_report)

    return db_report


# ───────────────────────── DELETE ─────────────────────────
@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.report_id == report_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    db.delete(report)
    db.commit()
    return None