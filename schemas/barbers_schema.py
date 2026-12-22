from pydantic import BaseModel, field_validator, Field, ValidationInfo
import re

class barbersResponse_detail(BaseModel):
    id: int
    name: str
    lastname: str
    phone: str
    isActive: bool


class barbersResponseTable(BaseModel):
    id
    name:str
    lastname:str
    phone:str
    isActive:bool



from pydantic import BaseModel, field_validator
import re


class BarberCreate(BaseModel):
    name: str
    lastname: str
    phone: str
    isActive: bool

    @field_validator("name", "lastname")
    @classmethod
    def validate_name(cls, value,info: ValidationInfo):
        value = value.strip()


        if not value:
            raise ValueError(f"{info.field_name} alanı boş bırakılamaz.")

        if len(value) < 2:
            raise ValueError(f"{info.field_name} en az 2 karakter olmalıdır.")

        if not re.fullmatch(r"[a-zA-ZçğıöşüÇĞİÖŞÜ]+", value):
            raise ValueError(f"{info.field_name} yalnızca harf içermelidir.")

        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        value = value.strip()

        if not re.fullmatch(r"05\d{9}", value):
            raise ValueError(
                "Telefon numarası '05XXXXXXXXX' formatında olmalıdır."
            )

        return value
    
class barbersResponseUpdate(BaseModel):
    id: int
    name: str | None = None
    lastname: str | None = None
    phone: str | None = None
    isActive: bool | None = None