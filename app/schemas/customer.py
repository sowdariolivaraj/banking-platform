from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

from app.models.customer import KYCStatus


class CustomerCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    password: str


class CustomerLogin(BaseModel):
    email: EmailStr
    password: str


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: str
    kyc_status: KYCStatus
    credit_score: int
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
