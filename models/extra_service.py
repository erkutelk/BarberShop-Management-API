from database import Base
from sqlalchemy import Column,Integer,String,Date,DateTime,Boolean,Numeric
from sqlalchemy.orm import relationship

class extra_service(Base):
    __tablename__='extra_service'
    id=Column(Integer,primary_key=True,index=True)
    service_name=Column(String(120),unique=True)
    price=Column(Numeric(10,2),nullable=False)
    isActive=Column(Boolean,default=True)
    description=Column(String(200))
    duration=Column(Integer,nullable=False)
    appointments = relationship(
        "Appointment",
        secondary="appointment_extra_service",
        back_populates="extra_services",
        viewonly=True,
    )