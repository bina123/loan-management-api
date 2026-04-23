# Loan Management API

A fintech-grade Loan Management REST API built with Python, 
FastAPI, PostgreSQL, and SQLAlchemy — demonstrating 
production-ready backend engineering patterns.

## Features

- JWT Authentication with role-based access (USER/ADMIN)
- Loan application with state machine (PENDING→APPROVED→CLOSED)
- EMI calculation using reducing balance formula
- Auto-generated repayment schedule on loan approval
- Idempotency keys on repayment endpoints
- Automatic loan closure when all EMIs paid
- Docker + Docker Compose
- GitHub Actions CI/CD

## Tech Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.12 |
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Auth | JWT (python-jose) |
| Validation | Pydantic |
| Testing | Pytest |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |

## Getting Started

### Local Development

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Start server
python run.py
```

### Docker

```bash
docker-compose up -d
```

### API Docs

FastAPI generates interactive docs automatically:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/v1/auth/register | Register user |
| POST | /api/v1/auth/login | Login |
| GET | /api/v1/auth/me | Get current user |

### Loans
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | /api/v1/loans | USER | Apply for loan |
| GET | /api/v1/loans | USER | List my loans |
| GET | /api/v1/loans/{id} | USER | Loan + EMI schedule |
| PUT | /api/v1/loans/{id}/approve | ADMIN | Approve + generate schedule |
| PUT | /api/v1/loans/{id}/reject | ADMIN | Reject loan |

### Repayments
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/v1/loans/{id}/repayments | Make EMI payment |
| GET | /api/v1/loans/{id}/repayments | Repayment summary |

## EMI Calculation

Standard reducing balance formula:

```
EMI = P × r × (1+r)^n / ((1+r)^n - 1)

P = Principal amount
r = Monthly interest rate (annual rate / 12 / 100)
n = Tenure in months
```

Example — ₹1,00,000 at 12% for 12 months = **₹8,884.88/month**

## Key Design Decisions

### State Machine
Loans follow a strict state machine:
```
PENDING → APPROVED → CLOSED
PENDING → REJECTED
```
Invalid transitions throw errors — you cannot approve an already approved loan.

### Idempotency
Every repayment requires a unique idempotency key. Duplicate requests return the existing payment without creating a new record — prevents double payments.

### EMI Schedule Generation
On loan approval the full repayment schedule is generated immediately — all 12 installments with exact principal and interest breakdown for each month.

### Automatic Loan Closure
When the last EMI is paid, the loan status automatically changes to CLOSED — no manual intervention needed.