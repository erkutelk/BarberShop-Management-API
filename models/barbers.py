from database import Base
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Barber(Base):
    __tablename__="barbers"
    id=Column(Integer,primary_key=True, index=True)
    name=Column(String(50))
    lastname=Column(String(50))
    phone=Column(String(11),primary_key=True)
    isActive=Column(Boolean,default=True)
    appointments = relationship("Appointment", back_populates="barber")
    user = relationship("User", back_populates="barber", uselist=False)
