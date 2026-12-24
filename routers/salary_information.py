from fastapi import APIRouter, Depends,HTTPException
from database import get_db
from sqlalchemy.orm import Session, joinedload
from schemas.salary_Information import salary_create, salary_response,salary_update
from models.salary_information import salaryInformation
from models.barbers import Barber

router = APIRouter()


@router.post("/salary_information/",response_model=salary_response)
def maas_bilgisi_ekle(maas_ekle: salary_create,db: Session = Depends(get_db)):
    maas_bilgisi = salaryInformation(
        personel_id=maas_ekle.personel_id,
        aylik_maas=maas_ekle.aylik_maas,
        aciklama=maas_ekle.aciklama,
        pirim=maas_ekle.pirim,
        odendi=maas_ekle.odendi,
        maas_tarihi=maas_ekle.maas_tarihi,
        odeme_tarihi=maas_ekle.odeme_tarihi
    )

    db.add(maas_bilgisi)
    db.commit()
    db.refresh(maas_bilgisi)

    return db.query(salaryInformation).options(joinedload(salaryInformation.personel)).filter(salaryInformation.id == maas_bilgisi.id).first()

@router.get("/salary_information/all", response_model=list[salary_response])
def tum_maas_bilgileri(db:Session = Depends(get_db)):
    personel_tum_maaslar=db.query(salaryInformation).all()
    return personel_tum_maaslar

@router.patch("/update-salary/{id}", response_model=salary_response)
def salary_update_method(
    id: int,
    salary_update: salary_update,
    db: Session = Depends(get_db)
):
    maas = db.query(salaryInformation).filter(
        salaryInformation.id == id
    ).first()

    if maas is None:
        raise HTTPException(
            status_code=404,
            detail="Maaş bilgisi bulunamadı"
        )

    update_data = salary_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(maas, key, value)

    db.commit()
    db.refresh(maas)

    return maas