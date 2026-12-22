import pytest


@pytest.fixture
def appointment_ids(client):
    customer_response = client.post(
        "/customers/",
        json={
            "first_name": "Ahmet",
            "last_name": "Yılmaz",
            "phone": "05551112233",
            "birth_date": None,
            "email": "ahmet@example.com",
            "password": "Güvenli123",
            "password_repeat": "Güvenli123",
        },
    )
    assert customer_response.status_code == 200

    barber_response = client.post(
        "/barbar/",
        json={
            "name": "Mehmet",
            "lastname": "Kaya",
            "phone": "05552223344",
            "isActive": True,
        },
    )
    assert barber_response.status_code == 200

    hair_response = client.post(
        "/hair-style/",
        json={
            "hairstyles_name": "Fade",
            "description": "Klasik fade saç modeli",
            "isActive": True,
            "price": 500,
        },
    )
    assert hair_response.status_code == 200

    extra_response = client.post(
        "/extra-service/",
        json={
            "service_name": "Sac Yikama",
            "price": 100,
            "isActive": True,
            "description": "Sac yikama hizmeti",
            "duration": 15,
        },
    )
    assert extra_response.status_code == 200

    return {
        "customer_id": customer_response.json()["id"],
        "barber_id": barber_response.json()["id"],
        "hair_design_id": hair_response.json()["id"],
        "extra_service_id": extra_response.json()["id"],
    }


def test_randevu_olusturup_iliskili_bilgileri_getir(client, appointment_ids):
    create_response = client.post(
        "/appointments/",
        json={
            "customer_id": appointment_ids["customer_id"],
            "barber_id": appointment_ids["barber_id"],
            "hair_design_id": appointment_ids["hair_design_id"],
            "appointment_date": "2027-01-10T14:00:00",
            "extra_service_ids": [appointment_ids["extra_service_id"]],
        },
    )

    assert create_response.status_code == 201
    appointment = create_response.json()

    assert appointment["customer"]["first_name"] == "Ahmet"
    assert appointment["customer"]["last_name"] == "Yılmaz"
    assert appointment["barber"]["name"] == "Mehmet"
    assert appointment["hair_design"]["hairstyles_name"] == "Fade"
    assert appointment["extra_services"][0]["service_name"] == "Sac Yikama"
    assert appointment["total_price"] == "600.00"

    get_response = client.get(f"/appointments/{appointment['id']}")

    assert get_response.status_code == 200
    assert get_response.json()["customer"]["first_name"] == "Ahmet"
    assert get_response.json()["barber"]["name"] == "Mehmet"


def test_ayni_berber_ve_saate_ikinci_randevu_reddedilir(
    client,
    appointment_ids,
):
    payload = {
        "customer_id": appointment_ids["customer_id"],
        "barber_id": appointment_ids["barber_id"],
        "hair_design_id": appointment_ids["hair_design_id"],
        "appointment_date": "2027-02-10T15:00:00",
        "extra_service_ids": [],
    }

    first_response = client.post("/appointments/", json=payload)
    second_response = client.post("/appointments/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_musait_saatlerde_dolu_randevu_yoktur(client, appointment_ids):
    payload = {
        "customer_id": appointment_ids["customer_id"],
        "barber_id": appointment_ids["barber_id"],
        "hair_design_id": appointment_ids["hair_design_id"],
        "appointment_date": "2027-03-10T10:00:00",
        "extra_service_ids": [],
    }
    create_response = client.post("/appointments/", json=payload)
    assert create_response.status_code == 201

    slots_response = client.get(
        "/appointments/available-slots",
        params={
            "barber_id": appointment_ids["barber_id"],
            "selected_date": "2027-03-10",
        },
    )

    assert slots_response.status_code == 200
    available_slots = slots_response.json()["available_slots"]
    assert "2027-03-10T10:00:00" not in available_slots
    assert "2027-03-10T11:00:00" in available_slots


def test_secili_saat_icin_20_dakikalik_alt_saatler(client, appointment_ids):
    occupied = client.post(
        "/appointments/",
        json={
            "customer_id": appointment_ids["customer_id"],
            "barber_id": appointment_ids["barber_id"],
            "hair_design_id": appointment_ids["hair_design_id"],
            "appointment_date": "2027-03-10T10:20:00",
            "extra_service_ids": [],
        },
    )
    assert occupied.status_code == 201

    response = client.get(
        "/appointments/available-minute-slots",
        params={
            "barber_id": appointment_ids["barber_id"],
            "selected_date": "2027-03-10",
            "selected_hour": 10,
        },
    )

    assert response.status_code == 200
    assert response.json()["available_slots"] == [
        "2027-03-10T10:00:00",
        "2027-03-10T10:40:00",
        "2027-03-10T11:00:00",
    ]
