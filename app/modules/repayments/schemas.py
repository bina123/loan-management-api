from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional

class RepaymentRequest(BaseModel):
    amount: float
    idempotency_key: str

class RepaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    loan_id: str
    amount: float
    idempotency_key: str
    payment_date: datetime
    created_at: datetime

class RepaymentSummary(BaseModel):
    loan_id: str
    total_paid: float
    total_remaining: float
    next_due_date: Optional[datetime]
    next_emi_amount: Optional[float]
    paid_installments: int
    remaining_installments: int
    repayments: List[RepaymentResponse]