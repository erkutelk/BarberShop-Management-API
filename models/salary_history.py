from database import Base
from sqlalchemy import Column, Integer, Date, DateTime, Boolean, Numeric, ForeignKey, String
from sqlalchemy.orm import relationship
from datetime import datetime


class salary_history(Base):
    __tablename__ = "salary_history"
    id = Column(Integer, primary_key=True, index=True)
    personel_id = Column(Integer,ForeignKey("barbers.id"),nullable=False)
    salary_id = Column(Integer,ForeignKey("salary_information.id"),nullable=False)
    aylik_maas = Column(Numeric(10, 2), nullable=False)
    prim = Column(Numeric(10, 2), nullable=True)
    maas_donemi = Column(Date, nullable=False)
    degisiklik_tarihi = Column(DateTime,default=datetime.utcnow,nullable=False)
    odendi = Column(Boolean, default=False, nullable=False)
    odendigi_tarih = Column(DateTime, nullable=True)
    personel = relationship("Barber")
    maas_bilgisi = relationship("salaryInformation")