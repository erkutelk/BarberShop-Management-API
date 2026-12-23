from database import Base
from sqlalchemy import Column,Integer,String,Date,DateTime,Boolean,Numeric,ForeignKey
from sqlalchemy.orm import relationship
from models.barbers import Barber

class salaryInformation(Base):
    __tablename__="salary_information"
    id=Column(Integer,primary_key=True,index=True)
    personel_id = Column(Integer, ForeignKey("barbers.id"), nullable=False)
    aylik_maas=Column(Numeric(10,2),nullable=False)
    aciklama=Column(String(500),nullable=False)
    pirim=Column(Numeric(10,2),nullable=True)
    odendi=Column(Boolean,default=True)
    maas_tarihi = Column(Date, nullable=False)
    odeme_tarihi = Column(Date, nullable=False)
    personel = relationship("Barber")