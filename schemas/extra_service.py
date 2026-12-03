from pydantic import BaseModel
from decimal import Decimal
class extraService(BaseModel):
    service_name:str
    price:Decimal
    isActive:bool