from database import Base, engine,get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends
from models.salary_history import salary_history
from schemas.salary_history import salary_history_response
from models.barbers import Barber
from models.salary_history import salary_history
Base.metadata.create_all(bind=engine)

router = APIRouter()


@router.get("/user/{id}", response_model=list[salary_history_response],summary="Personellerin eskiden aldıkları maaşlar",description="Personelin alıkları maaşlar, eskiden aldığı maaş bilgileri ödenen maaş bilgileri")
def eski_maas_bilgileri(
    id: int,
    db: Session = Depends(get_db),
):
    rows = (db.query(salary_history, Barber).join(Barber, salary_history.personel_id == Barber.id).filter(salary_history.personel_id == id).all())

    return [
        {
            "name": barber.name,
            "lastname": barber.lastname,
            "aylik_maas": history.aylik_maas,
            "prim": history.prim,
            "maas_donemi": history.maas_donemi,
            "odendi": history.odendi,
            "degisiklik_tarihi": history.degisiklik_tarihi,
            "odendigi_tarih": history.odendigi_tarih,
        }
        for history, barber in rows
    ]