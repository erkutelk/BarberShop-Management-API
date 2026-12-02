from fastapi import APIRouter,Depends,HTTPException
from models.extra_service import extra_service
from schemas.extra_service import extraService
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/')
def extra_service_name(extra_service_add_object:extraService,db:Session=Depends(get_db)):

    extra_service_add = extra_service(
    service_name=extra_service_add_object.service_name,
    price=extra_service_add_object.price,
    isActive=extra_service_add_object.isActive
)

    db.add(extra_service_add)
    db.commit()
    db.refresh(extra_service_add)
    return extra_service_add