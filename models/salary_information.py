from database import Base
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship

class salaryInformation(Base):
    __tablename__ = "salary_information"
    id = Column(Integer, primary_key=True, index=True)
    personel_id = Column(Integer,ForeignKey("barbers.id"),nullable=False,unique=True)
    aylik_maas = Column(Numeric(10, 2), nullable=False)
    aciklama = Column(String(500), nullable=True)
    pirim = Column(Numeric(10, 2), nullable=True)
    odendi = Column(Boolean, default=False, nullable=False)
    maas_tarihi = Column(DateTime, nullable=False)
    odeme_tarihi = Column(DateTime, nullable=True)
    personel = relationship("Barber")