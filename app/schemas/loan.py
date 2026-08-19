from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.models.loan import LoanType, LoanStatus


class LoanApplicationCreate(BaseModel):
    loan_type: LoanType
    principal_amount: Decimal
    tenure_months: int


class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    loan_type: LoanType
    status: LoanStatus
    principal_amount: Decimal
    interest_rate: float
    tenure_months: int
    monthly_installment: Optional[Decimal]
    credit_score_at_application: Optional[int]
    risk_rating: Optional[str]
    created_at: datetime
    approved_at: Optional[datetime]
