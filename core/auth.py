from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from core.config import JWT_SECRET_KEY, JWT_ALGORITHM


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    # İstekte gelen JWT tokenını doğrular ve bu tokenın hangi kullanıcıya ait olduğunu bulur.
    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Geçersiz oturum.")

    except JWTError:
        raise HTTPException(status_code=401, detail="Geçersiz oturum.")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Kullanıcı bulunamadı.")

    return user


def require_role(*allowed_roles: str):
    # Verilen rollerin dışında kullanıcıların korunan endpointlere erişmesini engeller.
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Bu işlemi yapmaya yetkiniz bulunmuyor.",
            )

        return current_user

    return role_checker