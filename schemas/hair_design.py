from pydantic import BaseModel
from decimal import Decimal

class harir_design_create(BaseModel):
    hairstyles_name:str
    description:str
    isActive:bool
    price:Decimal

class harir_design_response(BaseModel):
    id:int
    hairstyles_name:str
    description:str
    isActive:bool
    price:Decimal