from fastapi import APIRouter,Depends,HTTPException
from models.inventory import Inventory
from schemas.inventory import inventory_create,inventory_update,inventory_response_table
from database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_

router=APIRouter()
@router.post("/",summary="Envanter kayıt")
def envanter_add(envanter:inventory_create,db:Session = Depends(get_db)):
    new_inventory_item=Inventory(
    name = envanter.name,
    description = envanter.description,
    quantity = envanter.quantity,
    min_quantity = envanter.min_quantity,
    unit = envanter.unit,
    purchase_price = envanter.purchase_price,
    active = envanter.active,
    notification = envanter.notification)

    db.add(new_inventory_item)
    db.commit()
    db.refresh(new_inventory_item)
    return {"message":"Başarılı bir şekilde ekelnmiştir"}

@router.delete("/delete/")
def inventory_delete(id:int,db:Session = Depends(get_db)):
    inventory_delete= db.query(Inventory).filter(Inventory.id==id).first()

    if not inventory_delete:
        raise HTTPException(
            status_code=404,detail="envanter kaydı bulunamadı")

    db.delete(inventory_delete)
    db.commit()

    return {"message":"Envanter başarılı bir şekilde silinmiştir"}


@router.patch("/update/")
def envanter_guncelle(
    id: int,
    envanter: inventory_update,
    db: Session = Depends(get_db)
):
    # Güncellenecek kaydı bul
    inventory_item = db.query(Inventory).filter(
        Inventory.id == id
    ).first()

    if not inventory_item:
        raise HTTPException(
            status_code=404,
            detail="Envanter kaydı bulunamadı."
        )

    # Sadece gönderilen alanları al
    update_data = envanter.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Güncellenecek herhangi bir bilgi gönderilmedi."
        )

    # Alanları güncelle
    for key, value in update_data.items():
        setattr(inventory_item, key, value)

    db.commit()
    db.refresh(inventory_item)

    return inventory_item


@router.get("/table/", response_model=list[inventory_response_table])
def envanter_tablo(
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db)
):
    if page < 1:
        raise HTTPException(
            status_code=400,
            detail="Sayfa numarası 1'den küçük olamaz."
        )

    if page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=400,
            detail="Sayfa boyutu 1 ile 100 arasında olmalıdır."
        )

    skip = (page - 1) * page_size

    table = (
        db.query(Inventory)
        .offset(skip)
        .limit(page_size)
        .all()
    )

    return table
