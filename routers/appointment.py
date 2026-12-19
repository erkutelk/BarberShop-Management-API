from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.appointment import Appointment
from models.appointment_extra_service import appointment_extra_service
from models.barbers import Barber
from models.customer import Customer
from models.extra_service import extra_service
from models.hair_design import Hairstyles
from schemas.appointment_schema import (
    AppointmentCreate,
    AppointmentResponse,
    AppointmentStatusUpdate,
)

router = APIRouter()

VALID_STATUSES = {"Bekliyor", "Onaylandi", "Tamamlandi", "Iptal"}


@router.post("/", response_model=AppointmentResponse, status_code=201)
def create_appointment(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db),
):
    if appointment_data.appointment_date <= datetime.now():
        raise HTTPException(
            status_code=422,
            detail="Randevu tarihi gelecekte olmalıdır",
        )

    customer = db.query(Customer).filter(
        Customer.id == appointment_data.customer_id,
        Customer.is_active == True,
    ).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Müşteri bulunamadı")

    barber = db.query(Barber).filter(
        Barber.id == appointment_data.barber_id,
        Barber.isActive == True,
    ).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Aktif berber bulunamadı")

    hair_design = db.query(Hairstyles).filter(
        Hairstyles.id == appointment_data.hair_design_id,
        Hairstyles.isActive == True,
    ).first()
    if hair_design is None:
        raise HTTPException(status_code=404, detail="Aktif saç tasarımı bulunamadı")

    extra_service_ids = set(appointment_data.extra_service_ids)
    extra_services = []
    if extra_service_ids:
        extra_services = db.query(extra_service).filter(
            extra_service.id.in_(extra_service_ids),
            extra_service.isActive == True,
        ).all()
        if len(extra_services) != len(extra_service_ids):
            raise HTTPException(
                status_code=404,
                detail="Seçilen ekstra hizmetlerden biri bulunamadı",
            )

    conflicting_appointment = db.query(Appointment).filter(
        Appointment.barber_id == appointment_data.barber_id,
        Appointment.appointment_date == appointment_data.appointment_date,
        Appointment.status != "Iptal",
    ).first()
    if conflicting_appointment:
        raise HTTPException(
            status_code=409,
            detail="Bu berber seçilen tarih ve saatte dolu",
        )

    total_price = Decimal(hair_design.price)
    for selected_service in extra_services:
        total_price += Decimal(selected_service.price)

    appointment = Appointment(
        customer_id=customer.id,
        barber_id=barber.id,
        hair_design_id=hair_design.id,
        appointment_date=appointment_data.appointment_date,
        status="Bekliyor",
        total_price=total_price,
    )
    db.add(appointment)
    db.flush()

    for selected_service in extra_services:
        db.add(
            appointment_extra_service(
                appointment_id=appointment.id,
                extra_service_id=selected_service.id,
            )
        )

    db.commit()
    db.refresh(appointment)
    return appointment


@router.get("/", response_model=list[AppointmentResponse])
def list_appointments(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return (
        db.query(Appointment)
        .order_by(Appointment.appointment_date.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()
    if appointment is None:
        raise HTTPException(status_code=404, detail="Randevu bulunamadı")
    return appointment


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
def update_appointment_status(
    appointment_id: int,
    status_data: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
):
    if status_data.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=422,
            detail=f"Geçersiz randevu durumu. Geçerli değerler: {sorted(VALID_STATUSES)}",
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()
    if appointment is None:
        raise HTTPException(status_code=404, detail="Randevu bulunamadı")

    appointment.status = status_data.status
    db.commit()
    db.refresh(appointment)
    return appointment
