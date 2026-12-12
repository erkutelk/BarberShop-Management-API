from pydantic import BaseModel
class barbersResponse_detail(BaseModel):
    id
    name:str
    lastname:str
    phone:str
    isActive:bool


class barbersResponseTable(BaseModel):
    id
    name:str
    lastname:str
    phone:str
    isActive:bool

class barbersResponseCreate(BaseModel):
    name:str
    lastname:str
    phone:str
    isActive:bool


class barbersResponseUpdate(BaseModel):
    name: str | None = None
    lastname: str | None = None
    phone: str | None = None
    isActive: bool | None = None