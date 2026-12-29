from pydantic import BaseModel,ConfigDict
from datetime import datetime
from decimal import Decimal


class inventory_create(BaseModel):
    name: str
    description: str | None = None
    quantity: Decimal = Decimal("0")
    min_quantity: Decimal = Decimal("5")
    unit: str = "adet"
    purchase_price: Decimal | None = None
    active: bool = True
    notification: bool = True


class inventory_response(BaseModel):
    name: str
    description: str | None = None
    quantity: Decimal
    min_quantity: Decimal
    unit: str
    purchase_price: Decimal | None = None
    active: bool
    created_at: datetime
    updated_at: datetime
    notification: bool

    model_config = ConfigDict(from_attributes=True)



class inventory_update(BaseModel):
    name: str | None = None
    description: str | None = None
    quantity: Decimal | None = None 
    min_quantity: Decimal | None = None
    unit: str | None = None
    purchase_price: Decimal | None = None
    active: bool | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    notification: bool | None = None

    model_config = ConfigDict(from_attributes=True)


class inventory_response_table(BaseModel):
    name: str
    quantity: Decimal
    unit: str
    purchase_price: Decimal | None = None
    active: bool
    notification: bool

    model_config = ConfigDict(from_attributes=True)