import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Testler için SQLite kullan
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from database import Base, get_db
from main import app


TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()



@pytest.fixture
def sac_tasarimi_ekle(client):
    def _sac_tasarimi_ekle(hairstyles_name, description, isActive, price):
        data = {
            "hairstyles_name": hairstyles_name,
            "description": description,
            "isActive": isActive,
            "price": price,
        }
        response = client.post("/hair-style/", json=data)
        return response

    return _sac_tasarimi_ekle


@pytest.fixture
def sac_tasarimi_sil(client):
    def _sac_tasarimi_sil_(delete_design_id):
        response = client.delete(f"/hair-style/delete-design/{delete_design_id}")
        return response

    return _sac_tasarimi_sil_

@pytest.fixture
def sac_tasarimi_guncelle(client):
    def _sac_tasarimi_guncelle(
        guncelle_id,
        hairstyles_name="Güncellenen Saç",
        description="Güncellenen açıklama",
        isActive=True,
        price=500
    ):
        data = {
            "hairstyles_name": hairstyles_name,
            "description": description,
            "isActive": isActive,
            "price": price
        }

        response = client.patch(
            f"/hair-style/update/{guncelle_id}",
            json=data
        )

        return response

    return _sac_tasarimi_guncelle

@pytest.fixture
def get_hair(client):
    def _get_hair_design(sac_id):
        response = client.get(f"/hair-style/{sac_id}")
        return response

    return _get_hair_design

from faker import Faker
fake = Faker("tr_TR")

@pytest.fixture
def rastgele_sac_verisi():
    return {
        "hairstyles_name": fake.name(),
        "description": fake.text(max_nb_chars=100),
        "isActive": fake.boolean(),
        "price": fake.random_int(min=100, max=2000)
    }


#-------------Barber

import pytest


def default_data(name: str, lastname: str, phone: str, isActive: bool):
    return {
        "name": name,
        "lastname": lastname,
        "phone": phone,
        "isActive": isActive
    }


@pytest.fixture
def barber_create(client):
    def _barber_create(name, lastname, phone, isActive):
        data = default_data(name, lastname, phone, isActive)
        response = client.post("/barbar/", json=data)

        return response

    return _barber_create

@pytest.fixture
def delete_barber(client):
    def _barber_delete(id):
        data=client.delete(f"/barbar/delete/{id}")
        return data
    return _barber_delete

@pytest.fixture
def get_berbar(client):
    def _get_barber(id):
        data=client.get(f"/barbar/info/{id}")
        return data
    return _get_barber


@pytest.fixture
def berbar_guncelle(client):
    def _berbar_guncelle(id):
        data = {
            "id": id,
            "name": "Bu bilgi güncellenmiştir"
        }

        response = client.patch(
            f"/barbar/update/{id}",
            json=data
        )

        return response

    return _berbar_guncelle
