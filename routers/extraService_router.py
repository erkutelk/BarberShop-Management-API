from fastapi import APIRouter,Depends,HTTPException,Query
from models.extra_service import extra_service
from schemas.extra_service import extraService,extraService_get,extraService_patch
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

from fastapi import Depends, Query
from sqlalchemy.orm import Session
from typing import Literal

@router.get("/search", response_model=list[extraService_get])
def extra_service_search(
    service_name: str | None = Query(None),
    description: str | None = Query(None),

    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),

    min_duration: int | None = Query(None, ge=0),
    max_duration: int | None = Query(None, ge=0),

    isActive: bool | None = Query(None),

    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),

    order_by: Literal["service_name", "price", "duration"] = "service_name",
    order: Literal["asc", "desc"] = "asc",

    db: Session = Depends(get_db)
):
    query = db.query(extra_service)

    # Hizmet adına göre arama
    if service_name:
        query = query.filter(extra_service.service_name.ilike(f"%{service_name}%"))

    # Açıklamaya göre arama
    if description:
        query = query.filter(extra_service.description.ilike(f"%{description}%"))

    # Minimum fiyat
    if min_price is not None:
        query = query.filter(extra_service.price >= min_price)

    # Maksimum fiyat
    if max_price is not None:
        query = query.filter(extra_service.price <= max_price)

    # Minimum süre
    if min_duration is not None:
        query = query.filter(extra_service.duration >= min_duration)

    # Maksimum süre
    if max_duration is not None:
        query = query.filter(extra_service.duration <= max_duration)

    # Aktif / pasif filtreleme
    if isActive is not None:
        query = query.filter(extra_service.isActive == isActive)

    # Sıralama
    order_column = getattr(extra_service, order_by)

    if order == "desc":
        query = query.order_by(order_column.desc())
    else:
        query = query.order_by(order_column.asc())

    # Sayfalama
    extra_service_data = query.offset(skip).limit(limit).all()

    return extra_service_data
@router.post('/',summary="Extra servis ekler")
def extra_service_name(extra_service_add_object:extraService,db:Session=Depends(get_db)):

    extra_service_add = extra_service(
    service_name=extra_service_add_object.service_name,
    price=extra_service_add_object.price,
    isActive=extra_service_add_object.isActive,
    description=extra_service_add_object.description,
    duration=extra_service_add_object.duration
)

    db.add(extra_service_add)
    db.commit()
    db.refresh(extra_service_add)
    return extra_service_add

@router.get("/{id}", response_model=extraService_get,summary="extra servis getirir")
def extra_service_get(id: int, db: Session = Depends(get_db)):

    extra_service_data = db.query(extra_service).filter(
        extra_service.id == id
    ).first()

    if extra_service_data is None:
        raise HTTPException(
            status_code=404,
            detail="Yazdığınız ekstra hizmet bulunamamaktadır."
        )

    return extra_service_data


@router.patch('/update/{id}', response_model=extraService_patch,summary="Extra servisleri günceller")
def extra_serviceUpdate(id: int,extra_service_update: extraService_patch,db: Session = Depends(get_db)):

    extra_service_data = db.query(extra_service).filter(extra_service.id == id).first()

    if extra_service_data is None:
        raise HTTPException(
            status_code=404,
            detail="Yazdığınız ekstra hizmet bulunamamaktadır."
        )

    update_data = extra_service_update.model_dump(exclude_unset=True)#Sadece gönderilen alanları güncelle anlamına gelir

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Güncellenecek herhangi bir bilgi gönderilmedi."
        )

    for key, value in update_data.items():
        setattr(extra_service_data, key, value)

    db.commit()
    db.refresh(extra_service_data)

    return extra_service_data

@router.delete("/delete/{id}",summary="extra servisleri siler")
def extra_service_delete(id: int, db: Session = Depends(get_db)):
    extra_service_delete = db.query(extra_service).filter(extra_service.id == id).first()

    if not extra_service_delete:
        raise HTTPException(
            status_code=404,
            detail="Extra service bulunamadı"
        )

    db.delete(extra_service_delete)
    db.commit()

    return {
        "message": f"Başarıyla silindi."
    }

@router.get(
    "/",
    response_model=list[extraService_get],
    summary="Ekstra hizmetleri sayfalı olarak listeler"
)
def butun_extra_serviceleri_getir(
    page: int = Query(1, ge=1, description="Sayfa numarası"),
    limit: int = Query(10, ge=1, le=100, description="Sayfa başına kayıt sayısı"),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * limit

    services = (
        db.query(extra_service)
        .order_by(extra_service.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return services