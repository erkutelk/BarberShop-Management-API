from fastapi import APIRouter,Depends,HTTPException
from models.barbers import Barber
from schemas.barbers_schema import barbersResponseCreate
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()
@router.post("/",summary="Berber Kayıt")
def barber_add(barber_add:barbersResponseCreate,db:Session=Depends(get_db)):

    new_barber=Barber(
        name = barber_add.name,
        lastname = barber_add.lastname,
        phone = barber_add.phone,
        isActive = barber_add.isActive)

    db.add(new_barber)
    db.commit()
    db.refresh(new_barber)
    return new_barber

@router.get("barber/info/{id}")
def barber_bilgi_getir(id:int,db:Session=Depends(get_db)):

    berber_get=db.query(Barber).filter(Barber.id==id).first()
    if berber_get is None:
        raise HTTPException(status_code=404,detail="This staff is not available")
    return berber_get

