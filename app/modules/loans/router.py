from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.db.models import User
from app.modules.auth.dependencies import get_current_user, get_admin_user
from app.modules.loans import service
from app.modules.loans.schemas import (
    LoanCreateRequest,
    LoanResponse,
    LoanListResponse
)
from typing import List

router = APIRouter(prefix="/api/v1/loans", tags=["Loans"])

@router.post("", response_model=LoanListResponse, status_code=201)
def apply_loan(
    request: LoanCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.apply_loan(db, current_user.id, request)

@router.get("", response_model=List[LoanListResponse])
def get_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_loans(db, current_user.id)

@router.get("/{loan_id}", response_model=LoanResponse)
def get_loan(
    loan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return service.get_loan(db, loan_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/{loan_id}/approve", response_model=LoanResponse)
def approve_loan(
    loan_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    try:
        return service.approve_loan(db, loan_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{loan_id}/reject", response_model=LoanResponse)
def reject_loan(
    loan_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    try:
        return service.reject_loan(db, loan_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))