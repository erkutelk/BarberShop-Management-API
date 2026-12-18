from pydantic import BaseModel


class AppointmentExtraServiceCreate(BaseModel):
    appointment_id: int
    extra_service_id: int