from datetime import date, datetime, time, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.auth import require_role
from database import get_db
from models.user import User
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
from models.hair_design import Hairstyles as HairStyle
from models.extra_service import extra_service as ExtraService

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


from datetime import datetime

from fastapi import Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, cast, String

@router.get("/", response_model=list[AppointmentResponse])
def list_appointments(
    # Genel arama
    search: str | None = Query(None),

    # Müşteri filtreleri
    customer_name: str | None = Query(None),
    customer_lastname: str | None = Query(None),
    customer_phone: str | None = Query(None,description="Müşteri telefon numarasını başında 0 olmadan, 10 haneli olarak giriniz. Örnek: 5XXXXXXXXX"),

    # Berber filtreleri
    barber_name: str | None = Query(None,description="Berber ismi"),
    barber_lastname: str | None = Query(None),
    barber_phone: str | None = Query(None),

    # Hizmet filtreleri
    hair_design: str | None = Query(None),
    extra_service: str | None = Query(None),

    # Randevu filtreleri
    status: str | None = Query(None),
    appointment_id: int | None = Query(None),

    # Ücret filtreleri
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),

    # Tarih filtreleri
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),

    # Sayfalama
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),

    # Sıralama
    sort_by: str = Query("appointment_date"),
    sort_order: str = Query("asc"),

    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    query = (
        db.query(Appointment)
        .outerjoin(Appointment.customer)
        .outerjoin(Appointment.barber)
        .outerjoin(Appointment.hair_design)
    )

    # Genel arama
    if search:
        search_filter = f"%{search}%"

        query = query.filter(
            or_(
                cast(Appointment.id, String).ilike(search_filter),
                Appointment.status.ilike(search_filter),
                Appointment.customer.has(
                    or_(
                        Customer.first_name.ilike(search_filter),
                        Customer.last_name.ilike(search_filter),
                        Customer.phone.ilike(search_filter)
                    )
                ),
                Appointment.barber.has(
                    or_(
                        Barber.name.ilike(search_filter),
                        Barber.lastname.ilike(search_filter),
                        Barber.phone.ilike(search_filter)
                    )
                ),
                Appointment.hair_design.has(
                    HairStyle.hairstyles_name.ilike(search_filter)
                ),
                Appointment.extra_services.any(
                    ExtraService.service_name.ilike(search_filter)
                )
            )
        )

    # Müşteri filtreleri
    if customer_name:
        query = query.filter(
            Customer.first_name.ilike(f"%{customer_name}%")
        )

    if customer_lastname:
        query = query.filter(
            Customer.last_name.ilike(f"%{customer_lastname}%")
        )

    if customer_phone:
        query = query.filter(
            Customer.phone.ilike(f"%{customer_phone}%")
        )

    # Berber filtreleri
    if barber_name:
        query = query.filter(
            Barber.name.ilike(f"%{barber_name}%")
        )

    if barber_lastname:
        query = query.filter(
            Barber.lastname.ilike(f"%{barber_lastname}%")
        )

    if barber_phone:
        query = query.filter(
            Barber.phone.ilike(f"%{barber_phone}%")
        )

    # Saç tasarımı
    if hair_design:
        query = query.filter(
            HairStyle.hairstyles_name.ilike(f"%{hair_design}%")
        )

    # Ek hizmet
    if extra_service:
        query = query.filter(
            Appointment.extra_services.any(
                ExtraService.service_name.ilike(f"%{extra_service}%")
            )
        )

    # Randevu durumu
    if status:
        query = query.filter(
            Appointment.status.ilike(f"%{status}%")
        )

    # Randevu ID
    if appointment_id is not None:
        query = query.filter(
            Appointment.id == appointment_id
        )

    # Ücret aralığı
    if min_price is not None:
        query = query.filter(
            Appointment.total_price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Appointment.total_price <= max_price
        )

    # Tarih aralığı
    if start_date:
        query = query.filter(
            Appointment.appointment_date >= start_date
        )

    if end_date:
        query = query.filter(
            Appointment.appointment_date <= end_date
        )

    # Tarih kontrolü
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Başlangıç tarihi bitiş tarihinden büyük olamaz."
        )

    # Ücret kontrolü
    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(
                status_code=400,
                detail="Minimum ücret maksimum ücretten büyük olamaz."
            )

    # Sıralama
    sort_columns = {
        "id": Appointment.id,
        "appointment_date": Appointment.appointment_date,
        "total_price": Appointment.total_price,
        "status": Appointment.status,
        "customer_name": Customer.first_name,
        "barber_name": Barber.name
    }

    if sort_by not in sort_columns:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz sıralama alanı."
        )

    if sort_order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Sıralama asc veya desc olmalıdır."
        )

    sort_column = sort_columns[sort_by]

    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # Sayfalama
    return (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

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
