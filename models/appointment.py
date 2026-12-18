from database import Base
from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import relationship


class Appointment(Base):
    __tablename__ = "appointment"

    id = Column(Integer, index=True, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    barber_id = Column(Integer, ForeignKey("barbers.id"), nullable=False)
    hair_design_id = Column(Integer, ForeignKey("hairstyles.id"), nullable=False)

    appointment_date = Column(DateTime, nullable=False)
    status = Column(String(30), default="Bekliyor", nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)

    customer = relationship("Customer", back_populates="appointments")
    barber = relationship("Barber", back_populates="appointments")
    hair_design = relationship("Hairstyles", back_populates="appointments")
    extra_services = relationship(
        "extra_service",
        secondary="appointment_extra_service",
        back_populates="appointments",
        viewonly=True,
    )