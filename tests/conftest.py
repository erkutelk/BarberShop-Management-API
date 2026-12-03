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