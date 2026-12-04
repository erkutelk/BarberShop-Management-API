from fastapi import APIRouter,Depends,HTTPException
from models.hair_design import Hairstyles
from schemas.hair_design import hair_design_create,hair_design_get,hair_design_response,hair_design_update
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/',summary='Saç tasarımı ekleme')
def sac_ekleme(sac_add:hair_design_create,db:Session=Depends(get_db)):

    new_sac=Hairstyles(
        hairstyles_name = sac_add.hairstyles_name,
        description = sac_add.description,
        isActive = sac_add.isActive,
        price = sac_add.price,
    )

    db.add(new_sac)
    db.commit()
    db.refresh(new_sac)
    return new_sac

@router.get('/all',summary='Bütün saç tasarımlarına getir')
def sac_getir(db: Session = Depends(get_db)):
    saclar = db.query(Hairstyles).all()
    return saclar


@router.get('/{id}',response_model=hair_design_get,summary='Id değerine göre saç getir')
def sac_getir(id:int,db: Session = Depends(get_db)):
    hair_first = db.query(Hairstyles).filter(Hairstyles.id == id).first()

    if hair_first is None:
        raise HTTPException(status_code=404,detail="Seçtiğiniz saç tasarımı bulunamadı")

    return hair_first

@router.patch('/update/{sacGuncelle}',response_model=hair_design_create)
def Sac_Guncelle(sacGuncelle:int,sac_guncelle:hair_design_update,db: Session = Depends(get_db)):
    guncelle = db.query(Hairstyles).filter(Hairstyles.id == sacGuncelle).first()

    if guncelle is None:
        raise HTTPException(status_code=404,detail="Seçtiğiniz saç tasarımı bulunamadı")
        


    if sac_guncelle.hairstyles_name is not None:
        guncelle.hairstyles_name = sac_guncelle.hairstyles_name

    if sac_guncelle.description is not None:
        guncelle.description = sac_guncelle.description

    if sac_guncelle.isActive is not None:
        guncelle.isActive = sac_guncelle.isActive

    if sac_guncelle.price is not None:
        guncelle.price = sac_guncelle.price


    db.commit()
    db.refresh(guncelle)

    return guncelle


@router.delete('/delete-design/{delete_id}')
def sac_sil(delete_id:int,db:Session = Depends(get_db)):
    book_delete = db.query(Hairstyles).filter(Hairstyles.id == delete_id).first()

    if book_delete is None:
        raise HTTPException(
            status_code=404,
            detail="Seçtiğiniz saç tasarımı bulunamadı"
        )
    db.delete(book_delete)
    db.commit()

    return {'message':'Personel başaryla silinmiştir'}