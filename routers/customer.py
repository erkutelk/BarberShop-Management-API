from fastapi import APIRouter,Depends,HTTPException
from models.customer import Customer
from sqlalchemy.orm import Session
from database import get_db
from schemas.customer import CustomerCreate

router = APIRouter()

@router.post("/employee-add")
def employee_add():
    return {"message": "Employee added"}

@router.post("/", summary="Müşteri kayıt")
def coustemer(coustemer:CustomerCreate,db:Session=Depends(get_db)):
    existing_customer=db.query(Customer).filter(
        Customer.phone==coustemer.phone
    ).first()

    if existing_customer:
        raise HTTPException(status_code=409,detail="Bu telefon numarasıyla kayıtlı müşteri zaten mevcut")
    
    new_coustemer = Customer(
        first_name=coustemer.first_name,
        last_name=coustemer.last_name,
        birth_date=coustemer.birth_date,
        phone=coustemer.phone,
        email=coustemer.email
    )
    db.add(new_coustemer)
    db.commit()
    db.refresh(new_coustemer)
    return new_coustemer
