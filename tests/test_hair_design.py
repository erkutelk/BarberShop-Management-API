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
def test_sac_tasarimi_ekle(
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

    if response.status_code in (200, 201):
        assert body["hairstyles_name"] == hairstyles_name
        assert body["description"] == description
        assert body["isActive"] == isActive
        assert float(body["price"]) == float(price)
        if "id" in body:
            sac_tasarimi_sil(body["id"])

