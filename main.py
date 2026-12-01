from fastapi import FastAPI
from routers.customer import router as customer_router # Ana projemiz
from database import Base, engine

app = FastAPI(
    title="Hair Salon Management System",
    description="Kuaför Yönetim Sistemi API",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

#Projemizi parçalra ayırdık bu yüzden bunu kullanmamız gerek
app.include_router(customer_router,prefix="/customers",tags=["Müşteriler"])
