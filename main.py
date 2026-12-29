from fastapi import FastAPI
from routers.customer import router as customer_router # Ana projemiz

from routers.barbers import router as barbar_router
from routers.hair_design import router as sac_ekleme
from routers.extraService_router import router as extraservice_router
from routers.auth import router as auth_router
from routers.appointment import router as appointment_router
from routers.salary_information import router as maas_bilgileri
from routers.salary_history import router as gecmis_maas_bilgileri
from routers.inventory import router as inventory_
from database import Base, engine

app = FastAPI(
    title="Hair Salon Management System",
    description="Kuaför Yönetim Sistemi API",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

#Projemizi parçalra ayırdık bu yüzden bunu kullanmamız gerek
# app.include_router(customer_router,prefix="/customers",tags=["Müşteriler"])

app.include_router(barbar_router,prefix="/barbar",tags=["Berber"])
app.include_router(sac_ekleme,prefix="/hair-style",tags=["Hair Style"])
app.include_router(customer_router,prefix="/customers",tags=["Müşteriler"])
app.include_router(extraservice_router,prefix="/extra-service",tags=["extra-service"])
app.include_router(auth_router,prefix="/auth",tags=["Kimlik Doğrulama"])
app.include_router(appointment_router,prefix="/appointments",tags=["Randevular"])
app.include_router(maas_bilgileri,prefix="/maas-bilgileri",tags=["Maaş Bilgileri"])
app.include_router(gecmis_maas_bilgileri,prefix="/salary-history",tags=["Eski Maaş Bilgileri"])
app.include_router(inventory_,prefix="/inventory",tags=["Envanter"])
