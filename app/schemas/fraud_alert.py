from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.models.fraud_alert import AlertSeverity, AlertStatus


class FraudAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    transaction_id: int
    reason: str
    severity: AlertSeverity
    status: AlertStatus
    created_at: datetime
    resolved_at: Optional[datetime]


class FraudAlertUpdate(BaseModel):
    status: AlertStatus
