import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from app.core.database import Base


class AccountType(str, enum.Enum):
    SAVINGS = "savings"
    CURRENT = "current"
    LOAN = "loan"


class AccountStatus(str, enum.Enum):
    ACTIVE = "active"
    FROZEN = "frozen"
    CLOSED = "closed"


def generate_account_number() -> str:
    return f"ACC{uuid.uuid4().int % 10**12:012d}"


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    account_number = Column(String(20), unique=True, index=True, default=generate_account_number)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    account_type = Column(Enum(AccountType), default=AccountType.SAVINGS, nullable=False)
    status = Column(Enum(AccountStatus), default=AccountStatus.ACTIVE, nullable=False)
    balance = Column(Numeric(14, 2), default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("Customer", back_populates="accounts")
    sent_transactions = relationship(
        "Transaction", foreign_keys="Transaction.from_account_id", back_populates="from_account"
    )
    received_transactions = relationship(
        "Transaction", foreign_keys="Transaction.to_account_id", back_populates="to_account"
    )
