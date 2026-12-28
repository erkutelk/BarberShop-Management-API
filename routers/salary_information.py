from fastapi import APIRouter, Depends,HTTPException
from database import get_db
from sqlalchemy.orm import Session, joinedload
from schemas.salary_Information import salary_create, salary_response,salary_update
from models.salary_information import salaryInformation
from models.barbers import Barber
from datetime import datetime

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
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

from fastapi import Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_

@router.get("/salary_information/all", response_model=list[salary_response])
def tum_maas_bilgileri(
    search: str | None = Query(None, description="Personel adı, soyadı veya açıklama"),

    name: str | None = Query(None),
    lastname: str | None = Query(None),

    min_salary: float | None = Query(None),
    max_salary: float | None = Query(None),

    min_pirim: float | None = Query(None),
    max_pirim: float | None = Query(None),

    odendi: bool | None = Query(None),

    maas_baslangic: datetime | None = Query(None),
    maas_bitis: datetime | None = Query(None),

    odeme_baslangic: datetime | None = Query(None),
    odeme_bitis: datetime | None = Query(None),

    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),

    sort_by: str = Query("id"),
    sort_order: str = Query("desc"),

    db: Session = Depends(get_db)
):
    query = db.query(salaryInformation).join(
        salaryInformation.personel
    )

    if search:
        search_filter = f"%{search}%"

        query = query.filter(
            or_(
                Barber.name.ilike(search_filter),
                Barber.lastname.ilike(search_filter),
                salaryInformation.aciklama.ilike(search_filter)
            )
        )

    # İsim filtresi
    if name:
        query = query.filter(
            Barber.name.ilike(f"%{name}%")
        )

    # Soyisim filtresi
    if lastname:
        query = query.filter(
            Barber.lastname.ilike(f"%{lastname}%")
        )

    # Maaş aralığı
    if min_salary is not None:
        query = query.filter(
            salaryInformation.aylik_maas >= min_salary
        )

    if max_salary is not None:
        query = query.filter(
            salaryInformation.aylik_maas <= max_salary
        )

    # Prim aralığı
    if min_pirim is not None:
        query = query.filter(
            salaryInformation.pirim >= min_pirim
        )

    if max_pirim is not None:
        query = query.filter(
            salaryInformation.pirim <= max_pirim
        )

    # Ödeme durumu
    if odendi is not None:
        query = query.filter(
            salaryInformation.odendi == odendi
        )

    # Maaş tarihi
    if maas_baslangic:
        query = query.filter(
            salaryInformation.maas_tarihi >= maas_baslangic
        )

    if maas_bitis:
        query = query.filter(
            salaryInformation.maas_tarihi <= maas_bitis
        )

    # Ödeme tarihi
    if odeme_baslangic:
        query = query.filter(
            salaryInformation.odeme_tarihi >= odeme_baslangic
        )

    if odeme_bitis:
        query = query.filter(
            salaryInformation.odeme_tarihi <= odeme_bitis
        )

    # Sıralama
    sort_columns = {
        "id": salaryInformation.id,
        "salary": salaryInformation.aylik_maas,
        "pirim": salaryInformation.pirim,
        "maas_tarihi": salaryInformation.maas_tarihi,
        "odeme_tarihi": salaryInformation.odeme_tarihi,
        "name": Barber.name,
        "lastname": Barber.lastname
    }

    if sort_by not in sort_columns:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz sıralama alanı"
        )

    if sort_order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Sıralama yönü asc veya desc olmalıdır"
        )

    sort_column = sort_columns[sort_by]

    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # Sayfalama
    personel_tum_maaslar = query.offset(skip).limit(limit).all()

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