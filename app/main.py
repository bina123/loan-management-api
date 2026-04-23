from fastapi import FastAPI
from app.db.base import Base, engine
from app.modules.auth.router import router as auth_router
from app.modules.loans.router import router as loan_router
from app.modules.repayments.router import router as repayment_router

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Loan Management API",
    description="Fintech-grade loan management system",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(loan_router)
app.include_router(repayment_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Loan Management API"
    }