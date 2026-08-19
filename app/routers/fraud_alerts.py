from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.fraud_alert import FraudAlert, AlertStatus
from app.schemas.fraud_alert import FraudAlertOut, FraudAlertUpdate

# NOTE: In production, these endpoints should be restricted to staff/admin
# roles via a separate auth dependency (e.g. get_current_staff_user).
router = APIRouter(prefix="/api/v1/fraud-alerts", tags=["Fraud Detection Dashboard"])


@router.get("", response_model=list[FraudAlertOut])
def list_alerts(status: AlertStatus | None = None, db: Session = Depends(get_db)):
    query = db.query(FraudAlert)
    if status:
        query = query.filter(FraudAlert.status == status)
    return query.order_by(FraudAlert.created_at.desc()).all()


@router.get("/{alert_id}", response_model=FraudAlertOut)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(FraudAlert).get(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}", response_model=FraudAlertOut)
def update_alert_status(alert_id: int, payload: FraudAlertUpdate, db: Session = Depends(get_db)):
    alert = db.query(FraudAlert).get(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.status = payload.status
    if payload.status in (AlertStatus.RESOLVED_LEGITIMATE, AlertStatus.RESOLVED_FRAUD):
        alert.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(alert)
    return alert
