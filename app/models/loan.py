import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Numeric, Float
from sqlalchemy.orm import relationship

from app.core.database import Base


class LoanStatus(str, enum.Enum):
    APPLIED = "applied"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ACTIVE = "active"
    CLOSED = "closed"
    DEFAULTED = "defaulted"


class LoanType(str, enum.Enum):
    PERSONAL = "personal"
    HOME = "home"
    AUTO = "auto"
    EDUCATION = "education"
    BUSINESS = "business"


class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    loan_type = Column(Enum(LoanType), nullable=False)
    status = Column(Enum(LoanStatus), default=LoanStatus.APPLIED, nullable=False)

    principal_amount = Column(Numeric(14, 2), nullable=False)
    interest_rate = Column(Float, nullable=False)          # annual %, set at approval
    tenure_months = Column(Integer, nullable=False)
    monthly_installment = Column(Numeric(14, 2), nullable=True)

    credit_score_at_application = Column(Integer, nullable=True)
    risk_rating = Column(String(20), nullable=True)         # e.g. "low" / "medium" / "high"

    created_at = Column(DateTime, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)

    customer = relationship("Customer", back_populates="loans")
