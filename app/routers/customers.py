from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_customer_id
from app.models.customer import Customer
from app.schemas.customer import CustomerOut

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


@router.get("/me", response_model=CustomerOut)
def get_my_profile(
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db),
):
    customer = db.query(Customer).get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    # NOTE: in production, restrict this to admin/staff roles only.
    customer = db.query(Customer).get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
