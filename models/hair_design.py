from database import Base
from sqlalchemy import Column,Integer,String,Date,DateTime,Boolean,Numeric
from sqlalchemy.orm import relationship

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Hairstyles(Base):
    __tablename__="hairstyles"
    id=Column(Integer,primary_key=True,index=True)
    hairstyles_name=Column(String(100),nullable=False)
    description=Column(String(500),nullable=False)
    isActive=Column(Boolean,default=True)
    price=Column(Numeric(10,2),nullable=False)
    appointments = relationship("Appointment", back_populates="hair_design")