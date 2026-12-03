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

class CustomerCreate(BaseModel):
    first_name:str
    last_name:str
    birth_date:date| None=None
    phone:str
    email:str |None=None



    @field_validator("first_name", "last_name")
    @classmethod
    def validate_names(cls, value: str, info: ValidationInfo):

        value = value.strip()

        if not value:
            raise ValueError(f"{info.field_name} alanı boş bırakılamaz.")

        if not re.fullmatch(r"[a-zA-ZçÇğĞıİöÖşŞüÜ ]+", value):
            raise ValueError("Emoji, rakam veya özel karakter giremezsiniz.")

        return value
    