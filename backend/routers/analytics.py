"""Admin Sales Analytics, CSV Reports, and Cafe Settings endpoints."""
from typing import Dict
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from backend.core.security import require_admin
from backend.database.connection import get_db
from backend.models.cafe_setting import CafeSetting
from backend.models.user import User
from backend.schemas.analytics import DashboardKPIs
from backend.services.analytics_service import compute_dashboard_kpis, generate_csv_report

router = APIRouter(prefix="/api/analytics", tags=["Analytics & Reports"])


@router.get("/dashboard", response_model=DashboardKPIs)
def get_dashboard_kpis(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return compute_dashboard_kpis(db)


@router.get("/reports/csv")
def download_csv_report(
    report_type: str = Query(default="orders", pattern="^(orders|inventory|customers)$"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    csv_content = generate_csv_report(db, report_type)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=brew_and_bloom_{report_type}_report.csv"},
    )


@router.get("/settings")
def get_cafe_settings(db: Session = Depends(get_db)) -> Dict[str, str]:
    rows = db.query(CafeSetting).all()
    return {r.setting_key: r.setting_value for r in rows}


@router.put("/settings")
def update_cafe_settings(
    updates: Dict[str, str],
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    for key, value in updates.items():
        row = db.query(CafeSetting).filter(CafeSetting.setting_key == key).first()
        if row:
            row.setting_value = str(value)
        else:
            db.add(CafeSetting(setting_key=key, setting_value=str(value)))
    db.commit()
    return {"message": "Cafe settings updated."}
