from fastapi import APIRouter, Depends
from database import get_db
from sqlalchemy.orm import Session, joinedload
from schemas.salary_Information import salary_create, salary_response
from models.salary_information import salaryInformation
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

@router.get('/salary_information/all')
def tum_maas_bilgileri(db:Session = Depends(get_db)):
    personel_tum_maaslar=db.query(salaryInformation).all()
    return personel_tum_maaslar