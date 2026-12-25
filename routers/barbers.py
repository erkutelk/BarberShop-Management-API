from fastapi import APIRouter,Depends,HTTPException
from models.barbers import Barber
from schemas.barbers_schema import BarberCreate, barbersResponseUpdate
from database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_


router = APIRouter()
@router.post("/",summary="Berber Kayıt")
def barber_add(barber_add: BarberCreate, db: Session = Depends(get_db)):

    phone_control=db.query(Barber).filter(Barber.phone==barber_add.phone).first()
    if phone_control:
        raise HTTPException(status_code=400,detail="Bu telefon numarası başka bir personele kayıtlı")

    new_barber=Barber(
        name = barber_add.name,
        lastname = barber_add.lastname,
        phone = barber_add.phone,
        isActive = barber_add.isActive)

    db.add(new_barber)
    db.commit()
    db.refresh(new_barber)
    return new_barber

@router.get("/search")
def barber_search(name: str = None, db: Session = Depends(get_db)):

    query = db.query(Barber)

    if name:
        query = query.filter(or_(Barber.name.ilike(f"%{name}%"),Barber.lastname.ilike(f"%{name}%")))

    berber_get = query.all()

    if not berber_get:
        raise HTTPException(
            status_code=404,
            detail="Personel kaydı yok"
        )

    return berber_get

@router.get("/list")
def barber_bilgi_getir(db: Session = Depends(get_db)):

    berber_get = db.query(Barber).all()

    if not berber_get:
        raise HTTPException(status_code=404,detail="No barbers found")

    return berber_get



@router.delete("/delete/{id}")
def barber_sil(id: int, db: Session = Depends(get_db)):
    berber_delete = db.query(Barber).filter(Barber.id == id).first()

    if not berber_delete:
        raise HTTPException(
            status_code=404,
            detail="Berber bulunamadı"
        )

    berber_isim = f"{berber_delete.name} {berber_delete.lastname}"

    db.delete(berber_delete)
    db.commit()

    return {
        "message": f"{berber_isim} başarıyla silindi."
    }


@router.patch("/update/{id}")
def update_barber(
    id: int,
    barber_guncelle: barbersResponseUpdate,
    db: Session = Depends(get_db)
):
    update_barber = db.query(Barber).filter(Barber.id == id).first()

    if update_barber is None:
        raise HTTPException(status_code=404, detail="Berber bulunamadı")

    update_data = barber_guncelle.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(update_barber, key, value)

    db.commit()
    db.refresh(update_barber)

    return update_barber