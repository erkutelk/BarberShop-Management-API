
import pytest


@pytest.mark.parametrize(
    "hairstyles_name, description, isActive, price, status_code",
    [
        pytest.param("Saç Tasarımı", "Açıklama", True, "123", 200, id="gecerli_kayit - Positive Test"),
        pytest.param("Saç Tasarımı", "", True, "", 422, id="bos_aciklama_ve_fiyat - Negatif Test"),
        pytest.param("", "Açıklama", "", "", 422, id="bos_isim_ve_isActive - Negatif Test"),
        pytest.param("", "", True, "123", 422, id="bos_isim_ve_aciklama - Negatif Test"),
        pytest.param("", "", True, "", 422, id="sadece_isActive_dolu - Negatif Test"),
        pytest.param("***", "//", True, "**", 422, id="ozel_karakterler - Negatif Test"),
        pytest.param("Saç Tasarımı", "❤️❤️", True, "123", 200, id="emoji_aciklama - Positive Test"),
        pytest.param("❤️🙋‍♂️", "Açıklama", True, "123", 422, id="emoji_isim - Negatif Test"),
        pytest.param("Saç Tasarımı", "Açıklama", False, "123", 200, id="pasif_kayit - Positive Test"),
        pytest.param("Saç Tasarımı", "Açıklama", True, "-50", 422, id="negatif_fiyat - Negatif Test"),
        pytest.param("Saç Tasarımı", "Açıklama", True, "0", 422, id="sifir_fiyat - Negatif Test"),
    ],
)
def test_sac_tasarimi_ekleme_validasyon_kontrolleri(
    sac_tasarimi_ekle,
    sac_tasarimi_sil,
    hairstyles_name,
    description,
    isActive,
    price,
    status_code,
):
    response = sac_tasarimi_ekle(hairstyles_name, description, isActive, price)

    assert response.status_code == status_code

    body = response.json()

    print("\nGönderilen veriler:")
    print(hairstyles_name, description, isActive, price)

    print("\nDönen JSON:")
    print(body)

    if response.status_code == 422:
        print("\n--- HATA MESAJLARI ---")

        for error in body["detail"]:
            print("Hatalı alan:", error["loc"][-1])
            print("Hata mesajı:", error["msg"])
            print("----------------------")

    if response.status_code in (200, 201):
        assert body["hairstyles_name"] == hairstyles_name
        assert body["description"] == description
        assert body["isActive"] == isActive
        assert float(body["price"]) == float(price)

        if "id" in body:
            sac_tasarimi_sil(body["id"])


def test_tum_sac_tasarimlarini_listeleme(
    client, sac_tasarimi_ekle, sac_tasarimi_sil, rastgele_sac_verisi
):
    Eklenen_saclar = []

    for a in range(1, 4):
        response_add = sac_tasarimi_ekle(**rastgele_sac_verisi)

        assert response_add.status_code == 200
        body = response_add.json()

        assert body["hairstyles_name"] == rastgele_sac_verisi["hairstyles_name"]
        assert body["description"] == rastgele_sac_verisi["description"]
        assert body["isActive"] == rastgele_sac_verisi["isActive"]
        assert float(body["price"]) == float(rastgele_sac_verisi["price"])

        Eklenen_saclar.append(body["id"])

    print(Eklenen_saclar)
    response = client.get("/hair-style/all")

    print("\nTüm saç tasarımları:")
    print(response.json())

    for id_delete in Eklenen_saclar:
        delete_response = sac_tasarimi_sil(id_delete)
        assert delete_response.status_code == 200

    assert response.status_code == 200


def test_mevcut_sac_tasarimini_guncelleme(
    sac_tasarimi_ekle,
    sac_tasarimi_guncelle,
    get_hair,
    sac_tasarimi_sil,
    rastgele_sac_verisi,
):
    eklenen = sac_tasarimi_ekle(**rastgele_sac_verisi)
    assert eklenen.status_code == 200
    sac_id = eklenen.json()["id"]

    guncelleme = sac_tasarimi_guncelle(
        sac_id, hairstyles_name="Yeni İsim", price=750
    )
    assert guncelleme.status_code == 200

    response = get_hair(sac_id)
    assert response.status_code == 200
    body = response.json()
    assert body["hairstyles_name"] == "Yeni İsim"
    assert float(body["price"]) == 750

    assert sac_tasarimi_sil(sac_id).status_code == 200


def test_mevcut_olmayan_sac_tasarimini_silme_hatasi(sac_tasarimi_sil):
    sac_tasarimi = sac_tasarimi_sil(100)
    assert sac_tasarimi.json()['detail'] == "Seçtiğiniz saç tasarımı bulunamadı"


def test_mevcut_olmayan_sac_tasarimini_getirme_hatasi(get_hair):
    response = get_hair("57")

    assert response.status_code == 404
    assert response.json()['detail'] == "Seçtiğiniz saç tasarımı bulunamadı"


def test_mevcut_olmayan_sac_tasarimini_guncelleme_hatasi(sac_tasarimi_guncelle):
    sac_tasarimi_guncelle_object = sac_tasarimi_guncelle("80")

    assert sac_tasarimi_guncelle_object.status_code == 404
    assert sac_tasarimi_guncelle_object.json()['detail'] == "Seçtiğiniz saç tasarımı bulunamadı"
