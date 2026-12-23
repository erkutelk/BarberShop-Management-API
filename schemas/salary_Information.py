
from pydantic import BaseModel, ConfigDict
from decimal import Decimal
from datetime import datetime
from schemas.barbers_schema import barbersResponse_detail


class salary_create(BaseModel):
    personel_id: int
    aylik_maas: Decimal
    aciklama: str
    pirim: Decimal
    odendi: bool
    maas_tarihi: datetime
    odeme_tarihi: datetime


class salary_response(BaseModel):
    id: int
    personel: barbersResponse_detail
    aylik_maas: Decimal
    aciklama: str
    pirim: Decimal
    odendi: bool
    maas_tarihi: datetime
    odeme_tarihi: datetime

    model_config = ConfigDict(from_attributes=True)
