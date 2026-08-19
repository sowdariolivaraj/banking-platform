import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_customer_id
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.transaction import DepositRequest, WithdrawalRequest, TransferRequest, TransactionOut
from app.services import fraud_detection

router = APIRouter(prefix="/api/v1/transactions", tags=["Transactions"])


def _get_owned_account(db: Session, account_id: int, customer_id: int) -> Account:
    account = db.query(Account).get(account_id)
    if not account or account.customer_id != customer_id:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.post("/deposit", response_model=TransactionOut, status_code=201)
def deposit(
    payload: DepositRequest,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    account = _get_owned_account(db, payload.account_id, customer_id)
    account.balance += payload.amount

    txn = Transaction(
        reference=str(uuid.uuid4()),
        to_account_id=account.id,
        transaction_type=TransactionType.DEPOSIT,
        status=TransactionStatus.COMPLETED,
        amount=payload.amount,
        description=payload.description,
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@router.post("/withdraw", response_model=TransactionOut, status_code=201)
def withdraw(
    payload: WithdrawalRequest,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    account = _get_owned_account(db, payload.account_id, customer_id)
    if account.balance < payload.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    account.balance -= payload.amount

    txn = Transaction(
        reference=str(uuid.uuid4()),
        from_account_id=account.id,
        transaction_type=TransactionType.WITHDRAWAL,
        status=TransactionStatus.COMPLETED,
        amount=payload.amount,
        description=payload.description,
    )
    db.add(txn)
    db.flush()  # get txn.id before fraud check

    alert = fraud_detection.evaluate_transaction(db, txn)
    if alert:
        txn.status = TransactionStatus.FLAGGED

    db.commit()
    db.refresh(txn)
    return txn


@router.post("/transfer", response_model=TransactionOut, status_code=201)
def transfer(
    payload: TransferRequest,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    from_account = _get_owned_account(db, payload.from_account_id, customer_id)
    to_account = db.query(Account).get(payload.to_account_id)
    if not to_account:
        raise HTTPException(status_code=404, detail="Destination account not found")
    if from_account.balance < payload.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    from_account.balance -= payload.amount
    to_account.balance += payload.amount

    txn = Transaction(
        reference=str(uuid.uuid4()),
        from_account_id=from_account.id,
        to_account_id=to_account.id,
        transaction_type=TransactionType.TRANSFER,
        status=TransactionStatus.COMPLETED,
        amount=payload.amount,
        description=payload.description,
    )
    db.add(txn)
    db.flush()

    alert = fraud_detection.evaluate_transaction(db, txn)
    if alert:
        txn.status = TransactionStatus.FLAGGED

    db.commit()
    db.refresh(txn)
    return txn


@router.get("/account/{account_id}", response_model=list[TransactionOut])
def get_account_transactions(
    account_id: int,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    _get_owned_account(db, account_id, customer_id)  # ownership check
    return (
        db.query(Transaction)
        .filter(
            (Transaction.from_account_id == account_id) | (Transaction.to_account_id == account_id)
        )
        .order_by(Transaction.created_at.desc())
        .all()
    )
