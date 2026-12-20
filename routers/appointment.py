from datetime import date, datetime, time, timedelta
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
WORK_START_HOUR = 10
WORK_END_HOUR = 18
SLOT_INTERVAL_MINUTES = 20


@router.get("/available-slots")
def available_appointment_slots(
    barber_id: int = Query(gt=0),
    selected_date: date = Query(),
    db: Session = Depends(get_db),
):
    barber = db.query(Barber).filter(
        Barber.id == barber_id,
        Barber.isActive == True,
    ).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Aktif berber bulunamadı")

    start = datetime.combine(selected_date, time(hour=WORK_START_HOUR))
    end = datetime.combine(selected_date, time(hour=WORK_END_HOUR))

    occupied = set(
        row.appointment_date
        for row in db.query(Appointment.appointment_date).filter(
            Appointment.barber_id == barber_id,
            Appointment.appointment_date >= start,
            Appointment.appointment_date <= end,
            Appointment.status != "Iptal",
        ).all()
    )

    available_slots = []
    for hour in range(WORK_START_HOUR, WORK_END_HOUR):
        slot = datetime.combine(selected_date, time(hour=hour))
        if slot > datetime.now() and slot not in occupied:
            available_slots.append(slot.isoformat())

    return {
        "barber_id": barber_id,
        "date": selected_date.isoformat(),
        "available_slots": available_slots,
    }


@router.get("/available-minute-slots")
def available_minute_slots(
    barber_id: int = Query(gt=0),
    selected_date: date = Query(),
    selected_hour: int = Query(ge=WORK_START_HOUR, lt=WORK_END_HOUR),
    db: Session = Depends(get_db),
):
    barber = db.query(Barber).filter(
        Barber.id == barber_id,
        Barber.isActive == True,
    ).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Aktif berber bulunamadı")

    start = datetime.combine(selected_date, time(hour=selected_hour))
    end = start + timedelta(hours=1)
    occupied = set(
        row.appointment_date
        for row in db.query(Appointment.appointment_date).filter(
            Appointment.barber_id == barber_id,
            Appointment.appointment_date >= start,
            Appointment.appointment_date <= end,
            Appointment.status != "Iptal",
        ).all()
    )

    available_slots = []
    slot = start
    while slot < end:
        if slot > datetime.now() and slot not in occupied:
            available_slots.append(slot.isoformat())
        slot += timedelta(minutes=SLOT_INTERVAL_MINUTES)

    next_hour_slot = end
    if (
        end.hour < WORK_END_HOUR
        and next_hour_slot > datetime.now()
        and next_hour_slot not in occupied
    ):
        available_slots.append(next_hour_slot.isoformat())

    if end.hour >= WORK_END_HOUR:
        available_slots = [
            slot
            for slot in available_slots
            if datetime.fromisoformat(slot) < datetime.combine(
                selected_date,
                time(hour=WORK_END_HOUR),
            )
        ]

    return {
        "barber_id": barber_id,
        "date": selected_date.isoformat(),
        "selected_hour": selected_hour,
        "interval_minutes": SLOT_INTERVAL_MINUTES,
        "available_slots": available_slots,
    }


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

    appointment_time = appointment_data.appointment_date
    if (
        appointment_time.minute not in {0, 20, 40}
        or appointment_time.second != 0
        or appointment_time.microsecond != 0
        or not WORK_START_HOUR <= appointment_time.hour < WORK_END_HOUR
    ):
        raise HTTPException(
            status_code=422,
            detail=f"Randevu saati {WORK_START_HOUR}:00 ile {WORK_END_HOUR}:00 arasında saat başı olmalıdır",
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
