"""
Simple credit/risk scoring for loan applications.

This is a transparent, rule-based scorer intended as a course-project
baseline. It can be swapped for a trained model later (e.g. logistic
regression / gradient boosting trained on repayment history features).
"""
from decimal import Decimal
from typing import Tuple

from app.models.customer import Customer


# Base annual interest rates by risk tier
RATE_BY_RISK = {
    "low": 8.5,
    "medium": 11.5,
    "high": 15.5,
}


def assess_risk(customer: Customer, principal_amount: Decimal, tenure_months: int) -> Tuple[str, float]:
    """
    Returns (risk_rating, annual_interest_rate) based on the customer's
    credit score and requested loan size relative to tenure.
    """
    score = customer.credit_score

    if score >= 750:
        risk = "low"
    elif score >= 650:
        risk = "medium"
    else:
        risk = "high"

    # Large loans relative to a short tenure push risk up a notch
    monthly_burden = principal_amount / max(tenure_months, 1)
    if monthly_burden > Decimal("50000") and risk == "low":
        risk = "medium"
    elif monthly_burden > Decimal("100000") and risk == "medium":
        risk = "high"

    return risk, RATE_BY_RISK[risk]


def calculate_emi(principal: Decimal, annual_rate: float, tenure_months: int) -> Decimal:
    """Standard EMI (equated monthly installment) formula."""
    p = float(principal)
    r = (annual_rate / 12) / 100  # monthly interest rate
    n = tenure_months

    if r == 0:
        emi = p / n
    else:
        emi = p * r * (1 + r) ** n / ((1 + r) ** n - 1)

    return Decimal(str(round(emi, 2)))
