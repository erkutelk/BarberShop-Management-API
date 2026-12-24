from pydantic import BaseModel
from datetime import date, datetime
from decimal import Decimal


class salary_history_response(BaseModel):
    name: str
    lastname: str
    aylik_maas: Decimal
    prim: Decimal
    maas_donemi: date
    odendi: bool
    degisiklik_tarihi: datetime
    odendigi_tarih: datetime | None = None