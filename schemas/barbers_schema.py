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