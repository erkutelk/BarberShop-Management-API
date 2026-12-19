from pydantic import BaseModel,EmailStr,field_validator,ValidationInfo,ConfigDict
from datetime import date
from datetime import date, datetime
import re

class CustomerResponse(BaseModel):
    id:int
    first_name:str
    last_name:str
    phone:str
    birth_date: date | None = None
    email: str | None = None
    created_at:datetime
    is_active:bool
    model_config = ConfigDict(from_attributes=True)

from pydantic import BaseModel, EmailStr, field_validator


from pydantic import BaseModel, EmailStr, field_validator, ValidationInfo, ConfigDict, model_validator
from datetime import date, datetime
import re


class CustomerCreate(BaseModel):
    # Müşterinin kayıt formundan alacağı bilgileri ve şifre kurallarını tanımlar.
    first_name: str
    last_name: str
    birth_date: date | None = None
    phone: str
    email: EmailStr
    password: str
    password_repeat: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        # Şifre uzunluğunun güvenli sınırlar içinde olmasını kontrol eder.
        if len(value) < 8:
            raise ValueError("Şifre en az 8 karakter olmalıdır.")
        if len(value) > 72:
            raise ValueError("Şifre en fazla 72 karakter olmalıdır.")

        return value

    @model_validator(mode="after")
    def validate_password_repeat(self):
        # Kullanıcının iki şifre alanına da aynı değeri yazmasını sağlar.
        if self.password != self.password_repeat:
            raise ValueError("Şifreler birbiriyle aynı değil.")

        return self