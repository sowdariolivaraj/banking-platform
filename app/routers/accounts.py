from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_customer_id
from app.models.account import Account
from app.schemas.account import AccountCreate, AccountOut

router = APIRouter(prefix="/api/v1/accounts", tags=["Accounts"])


@router.post("", response_model=AccountOut, status_code=201)
def open_account(
    payload: AccountCreate,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    account = Account(
        customer_id=customer_id,
        account_type=payload.account_type,
        balance=payload.initial_deposit,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@router.get("", response_model=list[AccountOut])
def list_my_accounts(
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    return db.query(Account).filter(Account.customer_id == customer_id).all()


@router.get("/{account_id}", response_model=AccountOut)
def get_account(
    account_id: int,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    account = db.query(Account).get(account_id)
    if not account or account.customer_id != customer_id:
        raise HTTPException(status_code=404, detail="Account not found")
    return account
