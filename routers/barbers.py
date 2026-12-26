from fastapi import APIRouter,Depends,HTTPException
from models.barbers import Barber
from schemas.barbers_schema import BarberCreate, barbersResponseUpdate,barbersResponseTable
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


    deger=f"{new_barber.name} {new_barber.lastname} başarılı bir şekilde eklenmiştir"
    db.add(new_barber)
    db.commit()
    db.refresh(new_barber)
    return {"message":deger}



from typing import Literal

@router.get("/list", response_model=list[barbersResponseTable])
def barber_bilgi_getir(
    name: str | None = None,
    search_type: Literal["startswith", "endswith", "contains", "exact"] = "contains",
    db: Session = Depends(get_db)
):
    query = db.query(Barber)

    if name and name.strip():
        name = name.strip()

        if search_type == "startswith":
            search = f"{name}%"
            condition = or_(Barber.name.ilike(search),Barber.lastname.ilike(search))

        elif search_type == "endswith":
            search = f"%{name}"
            condition = or_(Barber.name.ilike(search),Barber.lastname.ilike(search))

        elif search_type == "exact":
            condition = or_(Barber.name.ilike(name),Barber.lastname.ilike(name))
        else:
            search = f"%{name}%"
            condition = or_(Barber.name.ilike(search),Barber.lastname.ilike(search))
        query = query.filter(condition)

    berber_get = query.all()

    if not berber_get:
        raise HTTPException(
            status_code=404,
            detail="Personel kaydı bulunamadı."
        )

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