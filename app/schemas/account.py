from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict

from app.models.account import AccountType, AccountStatus


class AccountCreate(BaseModel):
    account_type: AccountType = AccountType.SAVINGS
    initial_deposit: Decimal = Decimal("0.00")


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_number: str
    customer_id: int
    account_type: AccountType
    status: AccountStatus
    balance: Decimal
    created_at: datetime
