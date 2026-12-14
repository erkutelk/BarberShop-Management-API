import pytest

def test_berber_olusturma_olumlu(barber_create):
    response = barber_create(
        "erkut",
        "elik",
        "011111111111",
        True
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "erkut"
    assert data["lastname"] == "elik"
    assert data["phone"] == "05537924041"
    assert data["isActive"] is True


import pytest

@pytest.mark.parametrize(
    "name, lastname, phone, isActive",
    [
        ("", " ", " ", True),
        (" ", " ", " ", True),
        ("", "Elik", "05837924045", True),
        ("Elik", " ", "05837924045", True),
        ("Elik", "Erkut", " ", True),
    ]
)
def test_berber_olusturma_eksik_bilgi_gonderme(
    barber_create, name, lastname, phone, isActive
):
    create_berber = barber_create(
        name, lastname, phone, isActive
    )
    
    response = create_berber.json()
    for a in response['detail']:
        print(a["msg"])

    assert create_berber.status_code == 422
    assert "detail" in response



def test_berber_silme(barber_create, delete_barber):
    berber_new = barber_create("Erkut", "Masa", "05537924045", True)
    response_new = berber_new.json()
    id_new_barber = response_new["id"]

    assert berber_new.status_code == 200
    assert response_new["name"] == "Erkut"
    assert response_new["lastname"] == "Masa"

    response_delete = delete_barber(id_new_barber)
    
    assert response_delete.json()["message"]=="Erkut Masa başarıyla silindi."
    assert response_delete.status_code == 200

def test_silinen_berber_duruyor_mu_kontrol(barber_create,delete_barber,get_berbar):
    berber_new = barber_create("Erkut", "Masa", "05537924045", True)
    assert berber_new.status_code==200,'Berber oluşturulurken sorun meydana geldi'

    get_berbar_getir=get_berbar(berber_new.json()['id']).json()
    assert berber_new.json()['name']==get_berbar_getir["name"]
    assert berber_new.json()['lastname']==get_berbar_getir["lastname"]
    assert berber_new.json()['phone']==get_berbar_getir["phone"]
    assert berber_new.json()['isActive']==get_berbar_getir["isActive"]

    assert delete_barber(berber_new.json()['id']).status_code==200
    assert get_berbar(berber_new.json()['id']).status_code==404


def test_berbar_guncelleme_olumlu(barber_create, get_berbar, berbar_guncelle,delete_barber):
    berber_new = barber_create("Erkut", "Masa", "05537924045", True)

    assert berber_new.status_code == 200

    berber_id = berber_new.json()["id"]

    response_get = get_berbar(berber_id)
    assert response_get.status_code == 200

    response_update = berbar_guncelle(berber_id)

    print(response_update.status_code)
    print(response_update.json())

    assert response_update.status_code == 200
    assert response_update.json()["name"] == "Bu bilgi güncellenmiştir"

    response_control = get_berbar(berber_id)

    assert response_control.json()["name"] == "Bu bilgi güncellenmiştir"

    #Berber silme
    assert delete_barber(response_control.json()['id']).status_code == 200

