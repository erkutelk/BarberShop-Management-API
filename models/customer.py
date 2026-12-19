from database import Base
from sqlalchemy import Column, Integer, String, Date, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Customer(Base):
    __tablename__ ="customers"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50))
    last_name=Column(String(220))
    birth_date=Column(Date, nullable=True)
    phone=Column(String(20),nullable=False)
    email=Column(String(50),nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    is_active = Column(Boolean, default=True)
    appointments = relationship("Appointment", back_populates="customer")
    user = relationship("User", back_populates="customer", uselist=False)
