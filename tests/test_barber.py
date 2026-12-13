import pytest

def test_berber_olusturma_olumlu(barber_create):
    response = barber_create(
        "erkut",
        "elik",
        "05537924041",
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

    # assert create_berber.status_code == 422
    # assert "detail" in response



