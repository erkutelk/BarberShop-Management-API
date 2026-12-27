from fastapi import APIRouter,Depends,HTTPException,Query
from models.customer import Customer
from sqlalchemy.orm import Session
from database import get_db
from schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from models.user import User
from core.security import hash_password
from core.auth import get_current_user, require_role

router = APIRouter()

@router.post("/", summary="Müşteri kayıt")
def coustemer(coustemer: CustomerCreate, db: Session = Depends(get_db)):
    # Müşteri ve kullanıcı kaydını birlikte oluşturur.
    existing_user = db.query(User).filter(
        User.email == str(coustemer.email)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Bu e-posta adresi kullanılıyor.",
        )

    existing_customer = db.query(Customer).filter(
        Customer.phone == coustemer.phone
    ).first()
    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Bu telefon numarasıyla kayıtlı müşteri zaten mevcut",
        )

    new_customer = Customer(
        first_name=coustemer.first_name,
        last_name=coustemer.last_name,
        birth_date=coustemer.birth_date,
        phone=coustemer.phone,
        email=str(coustemer.email),
    )
    db.add(new_customer)
    db.flush()

    new_user = User(
        email=str(coustemer.email),
        password_hash=hash_password(coustemer.password),
        role="customer",
        customer_id=new_customer.id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_customer)

    return new_customer

from typing import Literal

from datetime import datetime
from sqlalchemy import func

@router.get("/all", summary="Müşterileri gör", response_model=list[CustomerResponse])
def musterileri_gor(
    search: str | None = Query(None),
    is_active: bool | None = Query(None),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Customer)

    if search:
        query = query.filter(
            Customer.first_name.ilike(f"%{search}%")
        )

    if is_active is not None:
        query = query.filter(Customer.is_active == is_active)

    if start_date:
        query = query.filter(Customer.created_at >= start_date)

    if end_date:
        query = query.filter(Customer.created_at <= end_date)

    offset = (page - 1) * limit

    customers = (
        query
        .order_by(Customer.id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    return customers



@router.post("/register")
def register(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    # /customers/register adresinden yeni müşteri hesabı ve giriş hesabı oluşturur.
    existing_user = db.query(User).filter(
        User.email == str(customer_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Bu e-posta adresi kullanılıyor.",
        )

    existing_customer = db.query(Customer).filter(
        Customer.phone == customer_data.phone
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Bu telefon numarasıyla kayıtlı müşteri mevcut.",
        )

    new_customer = Customer(
        first_name=customer_data.first_name,
        last_name=customer_data.last_name,
        birth_date=customer_data.birth_date,
        phone=customer_data.phone,
        email=str(customer_data.email),
    )

    db.add(new_customer)
    db.flush()

    new_user = User(
        email=str(customer_data.email),
        password_hash=hash_password(customer_data.password),
        role="customer",
        customer_id=new_customer.id,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_customer)

    return {
        "message": "Üyelik başarıyla oluşturuldu.",
        "customer_id": new_customer.id,
    }


@router.get("/me", response_model=CustomerResponse)
def get_my_customer_profile(
    current_user: User = Depends(get_current_user),
):
    # Token sahibi olan kullanıcının bağlı müşteri kaydını döndürür.
    if current_user.customer is None:
        raise HTTPException(
            status_code=404,
            detail="Müşteri hesabı bulunamadı.",
        )

    return current_user.customer


@router.patch("/me", response_model=CustomerResponse)
def update_my_customer_profile(
    update_data: CustomerUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    customer = current_user.customer
    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Müşteri hesabı bulunamadı.",
        )

    changes = update_data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Güncellenecek herhangi bir bilgi gönderilmedi.",
        )

    if "email" in changes:
        new_email = str(changes["email"])
        existing_user = db.query(User).filter(
            User.email == new_email,
            User.id != current_user.id,
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Bu e-posta adresi başka bir hesapta kullanılıyor.",
            )

    if "phone" in changes:
        new_phone = changes["phone"]
        existing_customer = db.query(Customer).filter(
            Customer.phone == new_phone,
            Customer.id != customer.id,
        ).first()
        if existing_customer:
            raise HTTPException(
                status_code=409,
                detail="Bu telefon numarası başka bir müşteride kullanılıyor.",
            )

    for key, value in changes.items():
        setattr(customer, key, value)

    if "email" in changes:
        current_user.email = str(changes["email"])

    db.commit()
    db.refresh(customer)

    return customer