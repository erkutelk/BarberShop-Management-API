from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    # Kullanıcının giriş ekranından göndereceği e-posta ve şifre formatıdır.
    email: EmailStr
    password: str