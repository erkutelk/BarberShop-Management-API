from sqlalchemy import Column,Integer,String,Date,DateTime,Boolean,Numeric,ForeignKey
from database import Base

class appointment_extra_service(Base):
    __tablename__='appointment_extra_service'
    id=Column(Integer,primary_key=True,index=True)
    appointmet_id=Column(Integer,ForeignKey("appointment.id"),nullable=False)
    extra_service_id=Column(Integer,ForeignKey('extra_service.id'),nullable=False)