from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional


class AppointmentCreate(BaseModel):
    customer_id: int
    barber_id: int
    hair_design_id: int
    appointment_date: datetime
    total_price: Decimal
    status: str = "Bekliyor"


class AppointmentUpdate(BaseModel):
    customer_id: Optional[int] = None
    barber_id: Optional[int] = None
    hair_design_id: Optional[int] = None
    appointment_date: Optional[datetime] = None
    total_price: Optional[Decimal] = None
    status: Optional[str] = None


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    barber_id: int
    hair_design_id: int
    appointment_date: datetime
    status: str
    total_price: Decimal
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class AppointmentCreate(BaseModel):
    customer_id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    hair_design_id: int = Field(gt=0)
    appointment_date: datetime
    extra_service_ids: list[int] = Field(default_factory=list)


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(min_length=2, max_length=30)


class AppointmentCustomer(BaseModel):
    id: int
    first_name: str
    last_name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)


class AppointmentBarber(BaseModel):
    id: int
    name: str
    lastname: str
    phone: str

    model_config = ConfigDict(from_attributes=True)


class AppointmentHairDesign(BaseModel):
    id: int
    hairstyles_name: str
    price: Decimal

    model_config = ConfigDict(from_attributes=True)


class AppointmentExtraService(BaseModel):
    id: int
    service_name: str
    price: Decimal
    duration: int

    model_config = ConfigDict(from_attributes=True)


class AppointmentResponse(BaseModel):
    id: int
    appointment_date: datetime
    status: str
    total_price: Decimal
    customer: AppointmentCustomer
    barber: AppointmentBarber
    hair_design: AppointmentHairDesign
    extra_services: list[AppointmentExtraService] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class AppointmentMyListResponse(BaseModel):
    id: int
    appointment_date: datetime
    status: str
    total_price: Decimal
    barber: AppointmentBarber
    hair_design: AppointmentHairDesign
    extra_services: list[AppointmentExtraService] = Field(default_factory=list)
    model_config = ConfigDict(from_attributes=True)