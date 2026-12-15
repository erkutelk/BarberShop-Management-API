from fastapi import APIRouter,Depends,HTTPException
from models.extra_service import extra_service
from schemas.extra_service import extraService,extraService_get
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/')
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

@router.get("/{id}", response_model=extraService_get)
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