from pydantic import BaseModel,Field,field_validator
from decimal import Decimal

class hair_design_create(BaseModel):
    hairstyles_name:str = Field(min_length=2,max_length=100)
    description:str =  Field(min_length=2,max_length=100)
    isActive:bool
    price:Decimal = Field(gt=0,max_digits=10,decimal_places=2)


    @field_validator("hairstyles_name")
    @classmethod
    def validate_name(cls, value):

        value = value.strip()

        if len(value) < 2:
            raise ValueError("Saç tasarımı adı en az 2 karakter olmalıdır.")

        if not any(char.isalpha() for char in value):
            raise ValueError("Saç tasarımı adı harf içermelidir.")

        return value


    @field_validator("price", mode="before")
    @classmethod
    def validate_price(cls, value):

        if isinstance(value, bool):
            raise ValueError("Fiyat geçerli bir sayı olmalıdır.")

        if isinstance(value, str):
            value = value.strip()

            if not value:
                raise ValueError("Fiyat boş bırakılamaz.")

            try:
                value = Decimal(value)
            except Exception:
                raise ValueError("Fiyat sadece sayısal değer olmalıdır.")

        return value

class hair_design_response(BaseModel):
    id:int
    hairstyles_name:str
    description:str
    isActive:bool
    price:Decimal


class hair_design_get(BaseModel):
    id:int
    hairstyles_name:str
    description:str
    isActive:bool
    price:Decimal

class hair_design_update(BaseModel):
    hairstyles_name:str
    description:str
    isActive:bool
    price:Decimal