from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from app.db.models import Loan, EMISchedule, LoanStatus, EMIStatus
import math

def calculate_emi(principal: float, annual_rate: float, months: int) -> float:
    """
    EMI = P × r × (1+r)^n / ((1+r)^n - 1)
    P = principal
    r = monthly interest rate
    n = tenure in months
    """
    if annual_rate == 0:
        return round(principal / months, 2)

    r = annual_rate / 12 / 100
    emi = principal * r * math.pow(1 + r, months) / (math.pow(1 + r, months) - 1)
    return round(emi, 2)

def generate_emi_schedule(
    loan_id: str,
    principal: float,
    annual_rate: float,
    months: int,
    start_date: datetime
) -> list:
    """Generate full repayment schedule with principal and interest breakdown"""
    emi = calculate_emi(principal, annual_rate, months)
    r = annual_rate / 12 / 100
    balance = principal
    schedule = []

    for i in range(1, months + 1):
        interest_component = round(balance * r, 2)
        principal_component = round(emi - interest_component, 2)

        # Last installment adjustment for rounding
        if i == months:
            principal_component = round(balance, 2)
            emi_amount = round(principal_component + interest_component, 2)
        else:
            emi_amount = emi

        balance = round(balance - principal_component, 2)
        due_date = start_date + relativedelta(months=i)

        schedule.append(EMISchedule(
            loan_id=loan_id,
            installment_number=i,
            due_date=due_date,
            amount=emi_amount,
            principal_component=principal_component,
            interest_component=interest_component,
            status=EMIStatus.PENDING
        ))

    return schedule

def apply_loan(db: Session, user_id: str, data):
    loan = Loan(
        user_id=user_id,
        amount=data.amount,
        interest_rate=data.interest_rate,
        tenure_months=data.tenure_months,
        purpose=data.purpose,
        status=LoanStatus.PENDING
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan

def get_loans(db: Session, user_id: str):
    return db.query(Loan).filter(Loan.user_id == user_id).all()

def get_loan(db: Session, loan_id: str, user_id: str):
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == user_id
    ).first()

    if not loan:
        raise ValueError("Loan not found")
    return loan

def approve_loan(db: Session, loan_id: str):
    loan = db.query(Loan).filter(Loan.id == loan_id).first()

    if not loan:
        raise ValueError("Loan not found")

    if loan.status != LoanStatus.PENDING:
        raise ValueError(f"Loan cannot be approved — current status is {loan.status}")

    # Calculate EMI
    emi = calculate_emi(loan.amount, loan.interest_rate, loan.tenure_months)

    # Update loan
    loan.status = LoanStatus.APPROVED
    loan.emi_amount = emi
    loan.approved_at = datetime.utcnow()

    # Generate full EMI schedule
    schedule = generate_emi_schedule(
        loan_id=loan.id,
        principal=loan.amount,
        annual_rate=loan.interest_rate,
        months=loan.tenure_months,
        start_date=datetime.utcnow()
    )

    for entry in schedule:
        db.add(entry)

    db.commit()
    db.refresh(loan)
    return loan

def reject_loan(db: Session, loan_id: str):
    loan = db.query(Loan).filter(Loan.id == loan_id).first()

    if not loan:
        raise ValueError("Loan not found")

    if loan.status != LoanStatus.PENDING:
        raise ValueError(f"Loan cannot be rejected — current status is {loan.status}")

    loan.status = LoanStatus.REJECTED
    db.commit()
    db.refresh(loan)
    return loan