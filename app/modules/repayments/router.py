from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.db.models import User
from app.modules.auth.dependencies import get_current_user
from app.modules.repayments import service
from app.modules.repayments.schemas import (
    RepaymentRequest,
    RepaymentResponse,
    RepaymentSummary
)

router = APIRouter(
    prefix="/api/v1/loans",
    tags=["Repayments"]
)

@router.post("/{loan_id}/repayments")
def make_repayment(
    loan_id: str,
    request: RepaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = service.make_repayment(
            db,
            loan_id=loan_id,
            user_id=current_user.id,
            amount=request.amount,
            idempotency_key=request.idempotency_key
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{loan_id}/repayments", response_model=RepaymentSummary)
def get_repayment_summary(
    loan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return service.get_repayment_summary(
            db,
            loan_id=loan_id,
            user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))