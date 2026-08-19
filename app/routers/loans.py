from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_customer_id
from app.models.customer import Customer
from app.models.loan import Loan, LoanStatus
from app.schemas.loan import LoanApplicationCreate, LoanOut
from app.services import credit_analysis

router = APIRouter(prefix="/api/v1/loans", tags=["Loans"])


@router.post("/apply", response_model=LoanOut, status_code=201)
def apply_for_loan(
    payload: LoanApplicationCreate,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    customer = db.query(Customer).get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    risk, rate = credit_analysis.assess_risk(customer, payload.principal_amount, payload.tenure_months)
    emi = credit_analysis.calculate_emi(payload.principal_amount, rate, payload.tenure_months)

    # Simple auto-decision: approve low/medium risk, send high risk to manual review
    status = LoanStatus.APPROVED if risk in ("low", "medium") else LoanStatus.UNDER_REVIEW

    loan = Loan(
        customer_id=customer_id,
        loan_type=payload.loan_type,
        status=status,
        principal_amount=payload.principal_amount,
        interest_rate=rate,
        tenure_months=payload.tenure_months,
        monthly_installment=emi,
        credit_score_at_application=customer.credit_score,
        risk_rating=risk,
        approved_at=datetime.utcnow() if status == LoanStatus.APPROVED else None,
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


@router.get("", response_model=list[LoanOut])
def list_my_loans(
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    return db.query(Loan).filter(Loan.customer_id == customer_id).all()


@router.get("/{loan_id}", response_model=LoanOut)
def get_loan(
    loan_id: int,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    loan = db.query(Loan).get(loan_id)
    if not loan or loan.customer_id != customer_id:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loan
