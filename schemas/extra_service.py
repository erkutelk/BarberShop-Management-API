from pydantic import BaseModel
from decimal import Decimal
class extraService(BaseModel):
    service_name:str
    price:Decimal
    isActive:bool
    description:str
    duration:int

class extraService_get(BaseModel):
    id:int | None=None
    service_name:str | None=None
    price:Decimal | None=None
    isActive:bool | None=None
    description:str | None=None
    duration:int | None=None

class extraService_patch(BaseModel):
    id:int | None=None
    service_name:str | None=None
    price:Decimal | None=None
    isActive:bool | None=None
    description:str | None=None
    duration:int | None=None