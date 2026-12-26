# Test Notları (TEST_NOTLARI.md)

- **Proje:** mteam Yayın REST API
- **Öğrenci:** Melike Şentürk (25015221048)
- **Test aracı:** `pytest 9.2.0` (izole `tmp_path` SQLite test veritabanı) ve canlı Flask sunucusu doğrulaması (`http://127.0.0.1:5055`)
- **Tarih:** 2026-12-26

---

## Zorunlu Test Senaryoları (T1–T10)

| No | Test girdisi | Beklenen sonuç | Gerçekleşen sonuç | Karar |
| --- | --- | --- | --- | --- |
| T1 | Veri yokken `GET /api/yayinlar` | `200` ve boş dizi | `200 OK`, `Content-Type: application/json`, gövde: `[]` | **Geçti** |
| T2 | Geçerli yayın ile `POST /api/yayinlar` (`Valorant ranked, Immortal'a çıkıyoruz`, `GeceAvcisi`, `Valorant`, `120`, `true`, `2026`) | `201`; yanıtta `id` ve kayıt bilgisi | `201 Created`, `id: 1`, tüm alanlar ve `olusturma: "2026-12-26 00:35:45"` döndü | **Geçti** |
| T3 | `POST /api/yayinlar` isteğinde `baslik` alanını çıkarın | `400` ve JSON hata mesajı | `400 Bad Request`, `{"hata": "'baslik' alanı zorunludur"}` | **Geçti** |
| T4 | `GET /api/yayinlar/9999` | `404` | `404 Not Found`, `{"hata": "9999 numaralı yayın bulunamadı"}` | **Geçti** |
| T5 | `PUT /api/yayinlar/1` ile `yayinci` alanını `"NisanciNova"` yapın, sonra `GET /api/yayinlar/1` çağırın | `200`; değişiklik GET yanıtında görünür | `PUT` `200 OK` döndü; sonraki `GET` yanıtında `yayinci: "NisanciNova"` göründü, diğer alanlar korundu | **Geçti** |
| T6 | `DELETE /api/yayinlar/1` yapın, sonra aynı `id` ile `GET /api/yayinlar/1` gönderin | `DELETE` `204`; sonraki `GET` `404` | `DELETE` `204 No Content` (boş gövde); sonraki `GET` `404 Not Found` (`{"hata": "1 numaralı yayın bulunamadı"}`) | **Geçti** |
| T7 | `?q=vAlOrAnT` (büyük/küçük harf karıştırarak) ile arama yapın | Yalnızca eşleşen kayıtlar döner | `200 OK`, yalnızca 1 eşleşen kayıt döndü (`Valorant ranked, Immortal'a çıkıyoruz`). `pytest`'te Türkçe `İMMORTAL` ve `ÇIKIYORUZ` aramaları da doğrulandı | **Geçti** |
| T8 | Sunucuyu durdurup yeniden başlatın, `GET /api/yayinlar` gönderin | Önceki kayıtlar korunur | Sunucu kapatılıp yeniden açıldı; önceki adımda eklenen `"Minecraft ile dev kale yapıyoruz"` (`id: 2`) kaydı korundu (`200 OK`, 1 kayıt) | **Geçti** |
| T9 | Bozuk JSON gövdesiyle (`{"baslik": "Eksik kapanis`) `POST /api/yayinlar` gönderin | `400` | `400 Bad Request`, `{"hata": "Geçersiz JSON gövdesi gönderildi"}` | **Geçti** |
| T10 | `GET /` | `200`; API adı ve endpoint listesi | `200 OK`, `api_adi: "mteam Yayın REST API"` ve 6 endpoint tanımı döndü | **Geçti** |

---

## Ek Otomatik Testler (`tests/test_api.py`)

T1–T10 senaryolarına ek olarak 8 sınır ve doğrulama testi daha yazılmıştır (toplam **18 test**):

1. `test_bos_q_tum_kayitlari_getirir` — `?q=` boşsa tüm kayıtlar döner.
2. `test_uzun_baslik_400` — 200 karakteri aşan başlık `400` döner.
3. `test_gecersiz_izleyici_sayisi_ve_boolean_reddi` — Negatif sayı veya `true` değeri `400` döner.
4. `test_gecersiz_yayin_yili_400` — `2010` öncesi veya gelecek yıl `400` döner.
5. `test_gecersiz_canli_mi_400` — `true`/`false`/`0`/`1` dışı değer `400` döner.
6. `test_olmayan_kaydi_guncelle_ve_sil_404` — Olmayan `id` ile `PUT` ve `DELETE` `404` döner.
7. `test_bos_veya_gecersiz_put_400` — Boş veya hatalı `PUT` `400` döner, mevcut kaydı bozmaz.
8. `test_sayisal_olmayan_id_ve_desteklenmeyen_yontem_json_doner` — `/api/yayinlar/abc` için `404`, `DELETE /api/yayinlar` için `405` JSON hatası döner.

---

## `pytest -v` Çıktısı

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\melik\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: c:\Users\melik\Desktop\pyhton\25015221048_MELIKE_SENTURK
collecting ... collected 18 items

tests/test_api.py::test_t1_veri_yokken_bos_dizi PASSED                   [  5%]
tests/test_api.py::test_t2_gecerli_yayin_ekleme PASSED                   [ 11%]
tests/test_api.py::test_t3_eksik_baslik_400 PASSED                       [ 16%]
tests/test_api.py::test_t4_olmayan_id_404 PASSED                         [ 22%]
tests/test_api.py::test_t5_put_guncelleme_ve_get PASSED                  [ 27%]
tests/test_api.py::test_t6_delete_ve_sonrasi_get_404 PASSED              [ 33%]
tests/test_api.py::test_t7_arama_buyuk_kucuk_harf_duyarsiz PASSED        [ 38%]
tests/test_api.py::test_t8_yeniden_baslatma_sonrasi_kalicilik PASSED     [ 44%]
tests/test_api.py::test_t9_bozuk_json_400 PASSED                         [ 50%]
tests/test_api.py::test_t10_ana_ekran_get_kok PASSED                     [ 55%]
tests/test_api.py::test_bos_q_tum_kayitlari_getirir PASSED               [ 61%]
tests/test_api.py::test_uzun_baslik_400 PASSED                           [ 66%]
tests/test_api.py::test_gecersiz_izleyici_sayisi_ve_boolean_reddi PASSED [ 72%]
tests/test_api.py::test_gecersiz_yayin_yili_400 PASSED                   [ 77%]
tests/test_api.py::test_gecersiz_canli_mi_400 PASSED                     [ 83%]
tests/test_api.py::test_olmayan_kaydi_guncelle_ve_sil_404 PASSED         [ 88%]
tests/test_api.py::test_bos_veya_gecersiz_put_400 PASSED                 [ 94%]
tests/test_api.py::test_sayisal_olmayan_id_ve_desteklenmeyen_yontem_json_doner PASSED [100%]

============================= 18 passed in 1.28s ==============================
```
