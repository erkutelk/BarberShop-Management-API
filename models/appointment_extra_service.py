from sqlalchemy import Column, Integer, ForeignKey
from database import Base


class appointment_extra_service(Base):
    __tablename__ = "appointment_extra_service"

    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(
        Integer,
        ForeignKey("appointment.id", ondelete="CASCADE"),
        nullable=False,
    )
    extra_service_id = Column(
        Integer,
        ForeignKey("extra_service.id", ondelete="CASCADE"),
        nullable=False,
    )