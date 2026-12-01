from fastapi import APIRouter,Depends,HTTPException
from models.hair_design import Hairstyles
from schemas.hair_design import harir_design_create
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/')
def sac_ekleme(sac_add:harir_design_create,db:Session=Depends(get_db)):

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