from fastapi import FastAPI
from routers.customer import router as customer_router # Ana projemiz

from routers.barbers import router as barbar_router
from routers.hair_design import router as sac_ekleme
from routers.extraService_router import router as extraservice_router

from database import Base, engine

app = FastAPI(
    title="Hair Salon Management System",
    description="Kuaför Yönetim Sistemi API",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

#Projemizi parçalra ayırdık bu yüzden bunu kullanmamız gerek
# app.include_router(customer_router,prefix="/customers",tags=["Müşteriler"])

app.include_router(barbar_router,prefix="/barbar/add",tags=["Yönetim"])
app.include_router(sac_ekleme,prefix="/hair-style",tags=["Yönetim"])
app.include_router(customer_router,prefix="/customers",tags=["Müşteriler"])

app.include_router(
    extraservice_router,
    prefix="/extra-service-add",
    tags=["Yönetim"]
)