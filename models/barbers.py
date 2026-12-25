from database import Base

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime
)


class Barber(Base):
    __tablename__ = "barbers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    lastname = Column(String(50), nullable=False)
    phone = Column(String(11), unique=True, nullable=False)
    isActive = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now())#Güncelleme yaptığımda onupdate ile program anlıyor
    appointments = relationship("Appointment", back_populates="barber")
    user = relationship("User", back_populates="barber", uselist=False)