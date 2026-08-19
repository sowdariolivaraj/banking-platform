from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, model_validator

from app.models.transaction import TransactionType, TransactionStatus


class DepositRequest(BaseModel):
    account_id: int
    amount: Decimal
    description: Optional[str] = None


class WithdrawalRequest(BaseModel):
    account_id: int
    amount: Decimal
    description: Optional[str] = None


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: Decimal
    description: Optional[str] = None

    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("from_account_id and to_account_id must differ")
        return self


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reference: str
    from_account_id: Optional[int]
    to_account_id: Optional[int]
    transaction_type: TransactionType
    status: TransactionStatus
    amount: Decimal
    description: Optional[str]
    created_at: datetime
