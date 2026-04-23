from sqlalchemy.orm import Session
from app.db.models import User
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

def register(db: Session, name: str, email: str, password: str):
    # Check existing user
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise ValueError("Email already registered")

    user = User(
        name=name,
        email=email,
        password=hash_password(password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(
        {"sub": user.id, "email": user.email, "role": user.role}
    )
    return {"token": token, "user": user}

def login(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password):
        raise ValueError("Invalid email or password")

    token = create_access_token(
        {"sub": user.id, "email": user.email, "role": user.role}
    )
    return {"token": token, "user": user}

def get_me(db: Session, user_id: str):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError("User not found")
    return user