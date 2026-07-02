from sqlalchemy.orm import Session

from app.auth.jwt import create_access_token
from app.auth.password import hash_password, verify_password
from app.models import Company, User


def register_user(db: Session, *, name: str, email: str, password: str) -> User:
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise ValueError("User already exists")

    company = Company(name=f"{name}'s Company")
    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role="employee",
        status="active",
        company=company,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, *, email: str, password: str) -> User | None:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash or ""):
        return None
    return user
