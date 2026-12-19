from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from jose import jwt
from sqlalchemy.orm import Session
from core.config import (
    JWT_ALGORITHM,
    JWT_SECRET_KEY,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from core.security import verify_password
from core.auth import get_current_user
from database import get_db
from models.user import User
from schemas.customer import CustomerResponse
from schemas.aurth import LoginRequest

router = APIRouter()

def create_access_token(data: dict) -> str:
    # Kullanıcının kimlik ve rol bilgilerini taşıyan süresi olan JWT token oluşturur.
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload.update({"exp": expire})

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    # E-posta ve şifreyi doğrular, doğruysa kullanıcıya giriş tokenı verir.
    user = db.query(User).filter(
        User.email == str(credentials.email)
    ).first()

    if not user or not verify_password(
        credentials.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="E-posta veya şifre hatalı.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Bu hesap aktif değil.",
        )

    token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role,
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
    }


@router.get("/me")
def get_current_profile(current_user: User = Depends(get_current_user)):
    # Giriş yapan kullanıcının hesap bilgilerini şifre olmadan döndürür.
    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "customer_id": current_user.customer_id,
        "barber_id": current_user.barber_id,
    }