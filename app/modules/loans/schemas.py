from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from app.db.models import LoanStatus, EMIStatus

class LoanCreateRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Loan amount")
    interest_rate: float = Field(..., gt=0, le=100, description="Annual interest rate")
    tenure_months: int = Field(..., gt=0, le=360, description="Tenure in months")
    purpose: Optional[str] = None

class EMIScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    installment_number: int
    due_date: datetime
    amount: float
    principal_component: float
    interest_component: float
    status: EMIStatus
    paid_at: Optional[datetime] = None

class LoanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    amount: float
    interest_rate: float
    tenure_months: int
    emi_amount: Optional[float] = None
    status: LoanStatus
    purpose: Optional[str] = None
    applied_at: datetime
    approved_at: Optional[datetime] = None
    emi_schedule: List[EMIScheduleResponse] = []

class LoanListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    amount: float
    interest_rate: float
    tenure_months: int
    emi_amount: Optional[float] = None
    status: LoanStatus
    purpose: Optional[str] = None
    applied_at: datetime