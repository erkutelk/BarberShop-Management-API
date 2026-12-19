from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="customer")
    is_active = Column(Boolean, nullable=False, default=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        unique=True,
        nullable=True,
    )

    barber_id = Column(
        Integer,
        ForeignKey("barbers.id"),
        unique=True,
        nullable=True,
    )

    customer = relationship("Customer", back_populates="user")
    barber = relationship("Barber", back_populates="user")