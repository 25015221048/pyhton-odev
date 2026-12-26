"""mteam Yayın REST API — pytest otomatik test paketi (T1–T10 ve ek doğrulama testleri)."""

from datetime import datetime
import pytest

from app import uygulama_olustur


@pytest.fixture
def test_db_yolu(tmp_path):
    """Her test için gerçek veritabanından ayrı, geçici bir SQLite dosyası döndürür."""
    return str(tmp_path / "test_yayinlar.db")


@pytest.fixture
def client(test_db_yolu):
    """İzole test veritabanıyla çalışan Flask test istemcisi."""
    app = uygulama_olustur({"TESTING": True, "DB_PATH": test_db_yolu})
    with app.test_client() as test_client:
        yield test_client


def ornek_yayin(**degisiklikler):
    """Testlerde kullanılan geçerli bir mteam yayın verisi döndürür."""
    veri = {
        "baslik": "Valorant ranked, Immortal'a çıkıyoruz",
        "yayinci": "GeceAvcisi",
        "oyun": "Valorant",
        "izleyici_sayisi": 120,
        "canli_mi": True,
        "yayin_yili": 2026,
    }
    veri.update(degisiklikler)
    return veri


def test_t1_veri_yokken_bos_dizi(client):
    """T1: Veri yokken GET /api/yayinlar 200 ve boş dizi döndürür."""
    yanit = client.get("/api/yayinlar")
    assert yanit.status_code == 200
    assert yanit.content_type.startswith("application/json")
    assert yanit.get_json() == []


def test_t2_gecerli_yayin_ekleme(client):
    """T2: Geçerli yayın ile POST /api/yayinlar 201 ve id içeren kayıt döndürür."""
    girdi = ornek_yayin()
    yanit = client.post("/api/yayinlar", json=girdi)
    assert yanit.status_code == 201
    assert yanit.content_type.startswith("application/json")
    veri = yanit.get_json()
    assert isinstance(veri["id"], int)
    assert veri["baslik"] == girdi["baslik"]
    assert veri["yayinci"] == girdi["yayinci"]
    assert veri["oyun"] == girdi["oyun"]
    assert veri["izleyici_sayisi"] == 120
    assert veri["canli_mi"] is True
    assert veri["yayin_yili"] == 2026
    assert "olusturma" in veri and veri["olusturma"]


def test_t3_eksik_baslik_400(client):
    """T3: POST isteğinde baslik alanı çıkarıldığında 400 ve JSON hata mesajı döner."""
    girdi = ornek_yayin()
    girdi.pop("baslik")
    yanit = client.post("/api/yayinlar", json=girdi)
    assert yanit.status_code == 400
    assert yanit.content_type.startswith("application/json")
    govde = yanit.get_json()
    assert "hata" in govde
    assert "baslik" in govde["hata"]


def test_t4_olmayan_id_404(client):
    """T4: GET /api/yayinlar/9999 isteği 404 ve JSON hata mesajı döndürür."""
    yanit = client.get("/api/yayinlar/9999")
    assert yanit.status_code == 404
    assert yanit.content_type.startswith("application/json")
    assert "hata" in yanit.get_json()


def test_t5_put_guncelleme_ve_get(client):
    """T5: PUT ile yayinci alanı değiştirildiğinde 200 döner ve GET yanıtında görünür."""
    ekleme = client.post("/api/yayinlar", json=ornek_yayin())
    yayin_id = ekleme.get_json()["id"]

    guncelleme = client.put(f"/api/yayinlar/{yayin_id}", json={"yayinci": "NisanciNova"})
    assert guncelleme.status_code == 200
    guncel = guncelleme.get_json()
    assert guncel["yayinci"] == "NisanciNova"
    # Güncellenmeyen alanlar korunur (kayıt tutarlılığı)
    assert guncel["baslik"] == "Valorant ranked, Immortal'a çıkıyoruz"
    assert guncel["izleyici_sayisi"] == 120

    detay = client.get(f"/api/yayinlar/{yayin_id}")
    assert detay.status_code == 200
    assert detay.get_json()["yayinci"] == "NisanciNova"


def test_t6_delete_ve_sonrasi_get_404(client):
    """T6: DELETE 204 döndürür; aynı id ile sonraki GET 404 döndürür."""
    ekleme = client.post("/api/yayinlar", json=ornek_yayin())
    yayin_id = ekleme.get_json()["id"]

    silme = client.delete(f"/api/yayinlar/{yayin_id}")
    assert silme.status_code == 204
    assert silme.get_data() == b""

    detay = client.get(f"/api/yayinlar/{yayin_id}")
    assert detay.status_code == 404
    assert "hata" in detay.get_json()


def test_t7_arama_buyuk_kucuk_harf_duyarsiz(client):
    """T7: ?q= ile büyük/küçük harf karıştırarak arama yalnızca eşleşen kayıtları döndürür."""
    client.post("/api/yayinlar", json=ornek_yayin(baslik="Valorant ranked, Immortal'a çıkıyoruz"))
    client.post(
        "/api/yayinlar",
        json=ornek_yayin(
            baslik="Minecraft ile dev kale yapıyoruz",
            yayinci="PixelPusula",
            oyun="Minecraft",
        ),
    )

    yanit = client.get("/api/yayinlar?q=vAlOrAnT")
    assert yanit.status_code == 200
    sonuclar = yanit.get_json()
    assert len(sonuclar) == 1
    assert sonuclar[0]["baslik"] == "Valorant ranked, Immortal'a çıkıyoruz"

    # Türkçe karakter duyarsız arama kontrolü (İ/I/ı ve Ç/ç)
    tr_yanit = client.get("/api/yayinlar?q=İMMORTAL")
    assert tr_yanit.status_code == 200
    assert len(tr_yanit.get_json()) == 1

    tr_yanit_2 = client.get("/api/yayinlar?q=ÇIKIYORUZ")
    assert tr_yanit_2.status_code == 200
    assert len(tr_yanit_2.get_json()) == 1


def test_t8_yeniden_baslatma_sonrasi_kalicilik(test_db_yolu):
    """T8: Uygulama yeniden başlatıldığında (yeni app örneği) önceki kayıtlar korunur."""
    ilk_app = uygulama_olustur({"TESTING": True, "DB_PATH": test_db_yolu})
    with ilk_app.test_client() as ilk_client:
        ekleme = ilk_client.post("/api/yayinlar", json=ornek_yayin())
        assert ekleme.status_code == 201
        eklenen_id = ekleme.get_json()["id"]

    ikinci_app = uygulama_olustur({"TESTING": True, "DB_PATH": test_db_yolu})
    with ikinci_app.test_client() as ikinci_client:
        liste = ikinci_client.get("/api/yayinlar")
        assert liste.status_code == 200
        kayitlar = liste.get_json()
        assert len(kayitlar) == 1
        assert kayitlar[0]["id"] == eklenen_id
        assert kayitlar[0]["oyun"] == "Valorant"


def test_t9_bozuk_json_400(client):
    """T9: Bozuk JSON gövdesiyle POST isteği 400 ve JSON hata mesajı döndürür."""
    yanit = client.post(
        "/api/yayinlar",
        data='{"baslik": "Eksik kapanis',
        content_type="application/json",
    )
    assert yanit.status_code == 400
    assert yanit.content_type.startswith("application/json")
    assert "hata" in yanit.get_json()


def test_t10_ana_ekran_get_kok(client):
    """T10: GET / isteği 200, API adı ve endpoint listesi döndürür."""
    yanit = client.get("/")
    assert yanit.status_code == 200
    assert yanit.content_type.startswith("application/json")
    govde = yanit.get_json()
    assert govde["api_adi"] == "mteam Yayın REST API"
    assert isinstance(govde["endpoints"], list)
    assert len(govde["endpoints"]) >= 6


def test_bos_q_tum_kayitlari_getirir(client):
    """q parametresi boş gönderildiğinde tüm kayıtlar döner."""
    client.post("/api/yayinlar", json=ornek_yayin(baslik="CS2 taktik"))
    client.post("/api/yayinlar", json=ornek_yayin(baslik="Genshin keşif", oyun="Genshin Impact"))
    yanit = client.get("/api/yayinlar?q=")
    assert yanit.status_code == 200
    assert len(yanit.get_json()) == 2


def test_uzun_baslik_400(client):
    """200 karakteri aşan baslik alanı 400 döndürür."""
    yanit = client.post("/api/yayinlar", json=ornek_yayin(baslik="A" * 201))
    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_gecersiz_izleyici_sayisi_ve_boolean_reddi(client):
    """Negatif izleyici sayısı veya boolean değer 400 döndürür."""
    negatif = client.post("/api/yayinlar", json=ornek_yayin(izleyici_sayisi=-5))
    assert negatif.status_code == 400
    boolean_hatasi = client.post("/api/yayinlar", json=ornek_yayin(izleyici_sayisi=True))
    assert boolean_hatasi.status_code == 400


def test_gecersiz_yayin_yili_400(client):
    """2010'dan küçük veya gelecek yıl 400 döndürür."""
    eski = client.post("/api/yayinlar", json=ornek_yayin(yayin_yili=1999))
    assert eski.status_code == 400
    gelecek = client.post(
        "/api/yayinlar", json=ornek_yayin(yayin_yili=datetime.now().year + 1)
    )
    assert gelecek.status_code == 400


def test_gecersiz_canli_mi_400(client):
    """canli_mi alanı true/false veya 0/1 dışında olursa 400 döndürür."""
    yanit = client.post("/api/yayinlar", json=ornek_yayin(canli_mi="evet"))
    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_olmayan_kaydi_guncelle_ve_sil_404(client):
    """Var olmayan id için PUT ve DELETE istekleri 404 döndürür."""
    put_yanit = client.put("/api/yayinlar/9999", json={"yayinci": "Test"})
    assert put_yanit.status_code == 404
    delete_yanit = client.delete("/api/yayinlar/9999")
    assert delete_yanit.status_code == 404


def test_bos_veya_gecersiz_put_400(client):
    """Boş gövde veya hatalı alanla PUT isteği 400 döndürür ve mevcut kaydı bozmaz."""
    ekleme = client.post("/api/yayinlar", json=ornek_yayin())
    yayin_id = ekleme.get_json()["id"]

    bos_put = client.put(f"/api/yayinlar/{yayin_id}", json={})
    assert bos_put.status_code == 400

    hatali_put = client.put(f"/api/yayinlar/{yayin_id}", json={"yayinci": "   "})
    assert hatali_put.status_code == 400

    kontrol = client.get(f"/api/yayinlar/{yayin_id}").get_json()
    assert kontrol["yayinci"] == "GeceAvcisi"


def test_sayisal_olmayan_id_ve_desteklenmeyen_yontem_json_doner(client):
    """Sayısal olmayan id 404, desteklenmeyen yöntem 405 JSON hatası döndürür."""
    yanit_404 = client.get("/api/yayinlar/abc")
    assert yanit_404.status_code == 404
    assert yanit_404.content_type.startswith("application/json")
    assert "hata" in yanit_404.get_json()

    yanit_405 = client.delete("/api/yayinlar")
    assert yanit_405.status_code == 405
    assert yanit_405.content_type.startswith("application/json")
    assert "hata" in yanit_405.get_json()
