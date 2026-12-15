from pydantic import BaseModel
from decimal import Decimal
class extraService(BaseModel):
    service_name:str
    price:Decimal
    isActive:bool
    description:str
    duration:int

class extraService_get(BaseModel):
    id:int
    service_name:str
    price:Decimal
    isActive:bool
    description:str
    duration:int