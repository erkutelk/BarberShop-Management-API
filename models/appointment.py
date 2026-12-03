from database import Base
from sqlalchemy import Column,Integer,String,Date,DateTime,Boolean,Numeric,ForeignKey

from sqlalchemy.sql import func


class appointment(Base):
    __tablename__="appointment"
    id=Column(Integer,index=True,primary_key=True)
    customer_id=Column(Integer,ForeignKey("customers.id"))
    barber_id=Column(Integer,ForeignKey("barbers.id"))
    hair_design_id=Column(Integer,ForeignKey("hairstyles.id"))

    appointment_date = Column(DateTime, nullable=False)
    status = Column(String, default="Bekliyor")
    total_price = Column(Numeric(10, 2), nullable=False)