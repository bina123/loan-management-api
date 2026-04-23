from sqlalchemy.orm import Session
from datetime import datetime
from app.db.models import (
    Repayment, Loan, EMISchedule,
    LoanStatus, EMIStatus
)

def make_repayment(
    db: Session,
    loan_id: str,
    user_id: str,
    amount: float,
    idempotency_key: str
):
    # Check loan exists and belongs to user
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == user_id
    ).first()

    if not loan:
        raise ValueError("Loan not found")

    if loan.status != LoanStatus.APPROVED:
        raise ValueError(
            f"Cannot make payment — loan status is {loan.status}"
        )

    # Check idempotency
    existing = db.query(Repayment).filter(
        Repayment.idempotency_key == idempotency_key
    ).first()

    if existing:
        return {
            "repayment": existing,
            "is_duplicate": True,
            "message": "Duplicate request — returning existing repayment"
        }

    # Find next pending EMI
    next_emi = db.query(EMISchedule).filter(
        EMISchedule.loan_id == loan_id,
        EMISchedule.status == EMIStatus.PENDING
    ).order_by(EMISchedule.installment_number).first()

    if not next_emi:
        raise ValueError("No pending EMI found for this loan")

    # Create repayment record
    repayment = Repayment(
        loan_id=loan_id,
        amount=amount,
        idempotency_key=idempotency_key,
        payment_date=datetime.utcnow()
    )
    db.add(repayment)

    # Mark EMI as paid
    next_emi.status = EMIStatus.PAID
    next_emi.paid_at = datetime.utcnow()

    # Check if all EMIs are paid — close loan
    pending_count = db.query(EMISchedule).filter(
        EMISchedule.loan_id == loan_id,
        EMISchedule.status == EMIStatus.PENDING
    ).count()

    if pending_count == 1:  # This was the last one
        loan.status = LoanStatus.CLOSED

    db.commit()
    db.refresh(repayment)

    return {
        "repayment": repayment,
        "is_duplicate": False,
        "message": "Payment successful",
        "loan_closed": loan.status == LoanStatus.CLOSED
    }

def get_repayment_summary(
    db: Session,
    loan_id: str,
    user_id: str
):
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == user_id
    ).first()

    if not loan:
        raise ValueError("Loan not found")

    repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan_id
    ).order_by(Repayment.payment_date).all()

    # Get next pending EMI
    next_emi = db.query(EMISchedule).filter(
        EMISchedule.loan_id == loan_id,
        EMISchedule.status == EMIStatus.PENDING
    ).order_by(EMISchedule.installment_number).first()

    # Count paid and pending
    paid_count = db.query(EMISchedule).filter(
        EMISchedule.loan_id == loan_id,
        EMISchedule.status == EMIStatus.PAID
    ).count()

    pending_count = db.query(EMISchedule).filter(
        EMISchedule.loan_id == loan_id,
        EMISchedule.status == EMIStatus.PENDING
    ).count()

    total_paid = sum(r.amount for r in repayments)
    total_remaining = loan.amount - total_paid

    return {
        "loan_id": loan_id,
        "total_paid": round(total_paid, 2),
        "total_remaining": round(max(total_remaining, 0), 2),
        "next_due_date": next_emi.due_date if next_emi else None,
        "next_emi_amount": next_emi.amount if next_emi else None,
        "paid_installments": paid_count,
        "remaining_installments": pending_count,
        "repayments": repayments
    }