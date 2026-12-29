from fastapi import APIRouter,Depends,HTTPException
from schemas.inventory import inventory_create,inventory_update,inventory_response_table
from database import get_db
from sqlalchemy import or_
from sqlalchemy.orm import Session
from decimal import Decimal
from models.inventory import Inventory
from typing import Literal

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

    search: str | None = None,

    min_stock: Decimal | None = None,
    max_stock: Decimal | None = None,

    stock_status: Literal["out_of_stock", "critical", "sufficient"] | None = None,

    min_price: Decimal | None = None,
    max_price: Decimal | None = None,

    sort_order: Literal["Küçükten Büyüğe", "Büyükten Küçüğe"] = "Küçükten Büyüğe",
    sort_by: Literal["id", "name", "quantity", "min_quantity", "purchase_price"] = "id",

    active: bool | None = None,
    notification: bool | None = None,

    db: Session = Depends(get_db)
):

    # Sayfalama kontrolü
    if page < 1:
        raise HTTPException(400, "Sayfa numarası geçersiz.")

    if page_size < 1 or page_size > 100:
        raise HTTPException(400, "Sayfa boyutu 1-100 arasında olmalıdır.")

    # Stok kontrolü
    if min_stock is not None and min_stock < 0:
        raise HTTPException(400, "Minimum stok negatif olamaz.")

    if max_stock is not None and max_stock < 0:
        raise HTTPException(400, "Maksimum stok negatif olamaz.")

    if min_stock is not None and max_stock is not None:
        if min_stock > max_stock:
            raise HTTPException(400, "Minimum stok maksimum stoktan büyük olamaz.")

    # Fiyat kontrolü
    if min_price is not None and min_price < 0:
        raise HTTPException(400, "Minimum fiyat negatif olamaz.")

    if max_price is not None and max_price < 0:
        raise HTTPException(400, "Maksimum fiyat negatif olamaz.")

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(400, "Minimum fiyat maksimum fiyattan büyük olamaz.")

    query = db.query(Inventory)

    # Metin araması
    if search and search.strip():
        keyword = f"%{search.strip()}%"

        query = query.filter(
            or_(
                Inventory.name.ilike(keyword),
                Inventory.description.ilike(keyword),
                Inventory.unit.ilike(keyword)
            )
        )

    # Stok aralığı
    if min_stock is not None:
        query = query.filter(Inventory.quantity >= min_stock)

    if max_stock is not None:
        query = query.filter(Inventory.quantity <= max_stock)

    # Stok durumu
    if stock_status == "out_of_stock":
        query = query.filter(Inventory.quantity <= 0)

    elif stock_status == "critical":
        query = query.filter(
            Inventory.quantity > 0,
            Inventory.quantity <= Inventory.min_quantity
        )

    elif stock_status == "sufficient":
        query = query.filter(
            Inventory.quantity > Inventory.min_quantity
        )

    # Fiyat aralığı
    if min_price is not None:
        query = query.filter(Inventory.purchase_price >= min_price)

    if max_price is not None:
        query = query.filter(Inventory.purchase_price <= max_price)

    # Aktiflik
    if active is not None:
        query = query.filter(Inventory.active == active)

    # Bildirim durumu
    if notification is not None:
        query = query.filter(Inventory.notification == notification)

    # Sıralama
    sort_columns = {
        "id": Inventory.id,
        "name": Inventory.name,
        "quantity": Inventory.quantity,
        "min_quantity": Inventory.min_quantity,
        "purchase_price": Inventory.purchase_price
    }

    column = sort_columns[sort_by]

    if sort_order == "Büyükten Küçüğe":
        query = query.order_by(column.desc())
    else:
        query = query.order_by(column.asc())

    # Sayfalama
    skip = (page - 1) * page_size

    return query.offset(skip).limit(page_size).all()


