import pytest

from database import Base
from tests.conftest import engine


@pytest.fixture(autouse=True)
def clean_extra_service_table():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


@pytest.fixture
def extra_service_payload():
    return {
        "service_name": "Sac Bakimi",
        "price": "250.50",
        "isActive": True,
        "description": "Sac icin ozel bakim hizmeti",
        "duration": 30,
    }


def create_extra_service(client, payload):
    return client.post("/extra-service/", json=payload)


def test_extra_service_create_success(client, extra_service_payload):
    response = create_extra_service(client, extra_service_payload)

    assert response.status_code == 200
    body = response.json()
    assert body["service_name"] == extra_service_payload["service_name"]
    assert float(body["price"]) == float(extra_service_payload["price"])
    assert body["isActive"] is True
    assert body["description"] == extra_service_payload["description"]
    assert body["duration"] == extra_service_payload["duration"]
    assert body["id"] is not None


@pytest.mark.parametrize(
    "missing_field",
    ["service_name", "price", "isActive", "description", "duration"],
)
def test_extra_service_create_requires_all_fields(
    client, extra_service_payload, missing_field
):
    extra_service_payload.pop(missing_field)

    response = create_extra_service(client, extra_service_payload)

    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.parametrize(
    "payload",
    [
        {
            "service_name": "Gecersiz Fiyat",
            "price": "not-a-number",
            "isActive": True,
            "description": "Gecersiz fiyat testi",
            "duration": 20,
        },
        {
            "service_name": "Gecersiz Sure",
            "price": "100",
            "isActive": True,
            "description": "Gecersiz sure testi",
            "duration": "not-a-number",
        },
    ],
)
def test_extra_service_create_rejects_invalid_field_types(client, payload):
    response = create_extra_service(client, payload)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_extra_service_get_success(client, extra_service_payload):
    created = create_extra_service(client, extra_service_payload)
    service_id = created.json()["id"]

    response = client.get(f"/extra-service/{service_id}")

    assert response.status_code == 200
    assert response.json()["service_name"] == extra_service_payload["service_name"]


def test_extra_service_get_missing_returns_not_found(client):
    response = client.get("/extra-service/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Yazdığınız ekstra hizmet bulunamamaktadır."


def test_extra_service_update_success(client, extra_service_payload):
    created = create_extra_service(client, extra_service_payload)
    service_id = created.json()["id"]

    response = client.patch(
        f"/extra-service/update/{service_id}",
        json={
            "service_name": "Guncellenen Bakim",
            "price": "300",
            "isActive": False,
            "duration": 45,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["service_name"] == "Guncellenen Bakim"
    assert float(body["price"]) == 300
    assert body["isActive"] is False
    assert body["duration"] == 45


def test_extra_service_update_missing_returns_not_found(client):
    response = client.patch(
        "/extra-service/update/999",
        json={"service_name": "Olmayan Hizmet"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Yazdığınız ekstra hizmet bulunamamaktadır."


def test_extra_service_update_without_fields_returns_bad_request(
    client, extra_service_payload
):
    created = create_extra_service(client, extra_service_payload)
    service_id = created.json()["id"]

    response = client.patch(f"/extra-service/update/{service_id}", json={})

    assert response.status_code == 400
    assert response.json()["detail"] == "Güncellenecek herhangi bir bilgi gönderilmedi."


def test_extra_service_delete_success(client, extra_service_payload):
    created = create_extra_service(client, extra_service_payload)
    service_id = created.json()["id"]

    response = client.delete(f"/extra-service/delete/{service_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Başarıyla silindi."
    assert client.get(f"/extra-service/{service_id}").status_code == 404


def test_extra_service_delete_missing_returns_not_found(client):
    response = client.delete("/extra-service/delete/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Extra service bulunamadı"


def test_extra_service_search(client):
    services = [
        {
            "service_name": "Sac Kesimi",
            "price": "150",
            "isActive": True,
            "description": "Profesyonel sac kesimi",
            "duration": 30,
        },
        {
            "service_name": "Sakal Kesimi",
            "price": "100",
            "isActive": True,
            "description": "Profesyonel sakal kesimi",
            "duration": 20,
        },
    ]
    for service in services:
        assert create_extra_service(client, service).status_code == 200

    response = client.get("/extra-service/search", params={"service_name": "sac"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["service_name"] == "Sac Kesimi"


def test_extra_service_pagination(client):
    for index in range(3):
        payload = {
            "service_name": f"Hizmet {index}",
            "price": "100",
            "isActive": True,
            "description": f"Aciklama {index}",
            "duration": 20,
        }
        assert create_extra_service(client, payload).status_code == 200

    first_page = client.get("/extra-service/", params={"page": 1, "limit": 2})
    second_page = client.get("/extra-service/", params={"page": 2, "limit": 2})

    assert first_page.status_code == 200
    assert len(first_page.json()) == 2
    assert second_page.status_code == 200
    assert len(second_page.json()) == 1