from fastapi import APIRouter,Depends,HTTPException
from models.extra_service import extra_service
from schemas.extra_service import extraService,extraService_get,extraService_patch
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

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

@router.delete("delete/{id}",summary="extra servisleri siler")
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

@router.get("/",summary="Bütün extra servisleri getirir")
def butun_extra_serviceleri_getir(db:Session=Depends(get_db)):
    all_extra_service=db.query(extra_service).all()

    
    if not all_extra_service:
        raise HTTPException(status_code=404,detail="No extra service found")

    return all_extra_service