"""
Rule-based fraud detection engine.

Starting point for the project: simple, explainable rules. Later this can be
swapped for/augmented with an ML classifier (e.g. isolation forest, logistic
regression on engineered features) trained on transaction history.
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.models.transaction import Transaction
from app.models.fraud_alert import FraudAlert, AlertSeverity


def evaluate_transaction(db: Session, transaction: Transaction) -> Optional[FraudAlert]:
    """
    Runs fraud rules against a transaction. If a rule fires, creates and
    returns a FraudAlert (not yet committed by this function's caller
    controls the commit). Returns None if the transaction looks clean.
    """
    reasons = []
    severity = AlertSeverity.LOW

    # Rule 1: large single transaction
    if transaction.amount >= Decimal(str(settings.FRAUD_LARGE_TXN_AMOUNT)):
        reasons.append(
            f"Transaction amount {transaction.amount} exceeds large-transaction threshold "
            f"({settings.FRAUD_LARGE_TXN_AMOUNT})"
        )
        severity = AlertSeverity.HIGH

    # Rule 2: velocity check - too many transactions from the same account in a short window
    if transaction.from_account_id is not None:
        window_start = datetime.utcnow() - timedelta(minutes=settings.FRAUD_VELOCITY_WINDOW_MINUTES)
        recent_count = (
            db.query(func.count(Transaction.id))
            .filter(
                Transaction.from_account_id == transaction.from_account_id,
                Transaction.created_at >= window_start,
            )
            .scalar()
        )
        if recent_count and recent_count >= settings.FRAUD_VELOCITY_MAX_COUNT:
            reasons.append(
                f"{recent_count} transactions from account {transaction.from_account_id} "
                f"within {settings.FRAUD_VELOCITY_WINDOW_MINUTES} minutes"
            )
            severity = AlertSeverity.CRITICAL if severity == AlertSeverity.HIGH else AlertSeverity.MEDIUM

    if not reasons:
        return None

    alert = FraudAlert(
        transaction_id=transaction.id,
        reason="; ".join(reasons),
        severity=severity,
    )
    db.add(alert)
    return alert
