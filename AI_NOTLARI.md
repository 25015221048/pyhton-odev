# Yapay Zekâ Kullanım Kaydı (AI_NOTLARI.md)

- **Öğrenci:** Melike Şentürk (25015221048)
- **Ders:** BPR281 – Python Programlama (Final Projesi)
- **Kullanılan araç:** Antigravity (yapay zekâ kodlama asistanı)
- **Proje konusu:** mteam Yayın REST API (`yayin` kaynağı)

---

## Prompt Kayıtları

### Prompt 1 — Konu ve Endpoint Planı
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amacım:** BPR201 finalinde yaptığım `mteam` oyun ve yayın sitesinin konusunu bu dersteki REST API şartnamesine uyarlamak; hangi alanları ve endpoint'leri kullanacağımı belirlemek.
- **Prompt metni:**
  > Hoca Python ödevi olarak böyle bir şey istiyor, ben de stream tarzı oyun sitesi yapmıştım. Konusu o olan bir final ödevi yapabilir miyiz?
  >
  > [Ek olarak `BPR281_Final_Projesi_Sartname.pdf` dosyası, önceki proje klasörüm (`c:\Users\melik\Desktop\oyun-sitesi`), adım soyadım ve öğrenci numaram paylaşıldı.]
  >
  > *(Not: İlk mesajdaki günlük selamlama ifadesi sadeleştirilmiştir.)*
- **Gelen yanıtın özeti:** `mteam` projesindeki yayın ve oyun yapısı incelendi. `Flask`, `sqlite3` ve `pytest` kullanarak tek kaynaklı (`yayin`) bir REST API önerildi. Tablo alanları `id`, `baslik`, `yayinci`, `oyun`, `izleyici_sayisi`, `canli_mi`, `yayin_yili`, `olusturma`; endpoint'ler ise `GET /`, `GET /api/yayinlar` (`?q=`), `GET /api/yayinlar/<id>`, `POST /api/yayinlar`, `PUT /api/yayinlar/<id>` ve `DELETE /api/yayinlar/<id>` olarak çıkarıldı.
- **Kararım ve nedeni:** Bu planı kullandım. Şartnamede istenen temel özelliklerin hepsini karşılıyor ve önceki projemdeki `GeceAvcisi`, `NisanciNova`, `PixelPusula` gibi isimlerle de uyumlu. Ödevde giriş/yetkilendirme ya da arayüz zorunlu olmadığı için eklemedim, projeyi sade tutmak istedim.

---

### Prompt 2 — Veritabanı Tablosu ve SQLite Dosyası
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amacım:** `yayin` tablosunu oluşturmak (`schema.sql`) ve SQLite ekleme/listeleme/güncelleme/silme işlemlerini `db.py` içinde toplamak.
- **Prompt metni:**
  > BPR281 şartnamesine uygun olarak mteam Yayın REST API için schema.sql ve db.py dosyalarını hazırla. SQLite bağlantıları her işlemden sonra try/finally ile güvenli şekilde kapatılsın, parametreli sorgular kullanılsın, ?q= araması büyük/küçük harf ve Türkçe karakter duyarsız çalışsın ve pytest testlerinde gerçek yayinlar.db dosyasından ayrı bir test veritabanı yolu verilebilsin.
- **Gelen yanıtın özeti:** `schema.sql` dosyasına `yayin` tablosu ve alan kısıtları (`canli_mi` için `0` veya `1` kontrolü gibi) yazıldı. `db.py` içinde bağlantı açma, tabloyu hazırlama ve CRUD fonksiyonları oluşturuldu. Her işlem sonunda bağlantı `try/finally` ile kapatıldı ve testlerde ayrı dosya yolu verebilmek için `db_yolu` parametresi eklendi.
- **Kararım ve nedeni:** Sonradan düzenleyerek kullandım. İlk yazdığımız `turkce_kucult` fonksiyonunda İngilizce `I` harfi Türkçe `ı` harfine döndüğü için arama sırasında bir eşleşme sorunu çıktı. Prompt 5'teki hatayı görünce onu `arama_normalize` olarak değiştirdik.

---

### Prompt 3 — API Rotaları, Kontroller ve Hata Mesajları
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amacım:** `app.py` içinde tüm endpoint'leri yazmak, gelen veriyi kontrol etmek ve hata durumlarında düz HTML yerine JSON (`{"hata": "..."}`) döndürmek.
- **Prompt metni:**
  > Flask ile app.py dosyasını yaz. uygulama_olustur fabrika fonksiyonu kullansın, test_config ile ayrı DB_PATH alabilsin. baslik (maks 200), yayinci (maks 100) ve oyun (maks 100) POST'ta zorunlu ve boş olmayan string olsun. izleyici_sayisi 0 ile 1000000 arasında tam sayı, canli_mi bool veya 0/1, yayin_yili ise 2010 ile güncel yıl arasında tam sayı olarak doğrulansın. Python'da bool'un int alt sınıfı olduğu unutulmasın. Bozuk JSON, boş gövde ve hatalı alanlar 400; olmayan id 404; desteklenmeyen yöntem 405; beklenmeyen veritabanı ve sunucu hataları 500 JSON hatası döndürsün.
- **Gelen yanıtın özeti:** Metin, tam sayı, `canli_mi` ve JSON gövdesi kontrolleri ayrı küçük fonksiyonlar olarak yazıldı. `izleyici_sayisi` ve `yayin_yili` için `isinstance(deger, bool)` kontrolü eklendi ki `true`/`false` sayı olarak kabul edilmesin. 404, 405, veritabanı ve genel sunucu hataları için JSON dönen hata yakalayıcılar eklendi.
- **Kararım ve nedeni:** Olduğu gibi kullandım. Her kontrol ayrı fonksiyonda olduğu için kodu okuması ve ne yaptığını takip etmesi kolay oldu. Ayrıca `PUT` isteğinde gönderilmeyen alanların eski halini koruması sayesinde sadece `yayinci` gibi tek bir alanı güncellerken diğer bilgiler silinmiyor.

---

### Prompt 4 — Pytest Testleri (T1–T10 ve Ek Kontroller)
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amacım:** Şartnamedeki T1–T10 testlerini ve birkaç sınır durumunu `pytest` ile otomatik olarak test edebilmek.
- **Prompt metni:**
  > tests/test_api.py dosyasını yaz. Her test tmp_path fixture'ı ile gerçek veritabanından ayrı geçici bir SQLite dosyası kullansın. Şartnamedeki T1'den T10'a kadar tüm senaryolar test fonksiyonu adlarında belirtilsin (test_t1_... ile test_t10_...). Ayrıca boş q parametresi, 200 karakteri aşan başlık, negatif izleyici sayısı, boolean tip reddi, geçersiz yıl, geçersiz canli_mi, olmayan id ile PUT/DELETE, boş/hatalı PUT gövdesi ve sayısal olmayan id / 405 JSON hata kontrolleri de eklensin.
- **Gelen yanıtın özeti:** `tests/test_api.py` içine toplam 18 test eklendi. T8 (sunucu kapanıp açıldığında verinin durması) testi için aynı geçici SQLite dosyasına bağlanan iki ayrı Flask uygulaması oluşturuldu.
- **Kararım ve nedeni:** Kullandım. Şartname en az 10 test istiyordu, ek sınır durumlarıyla beraber 18 test oldu. Hepsi `tmp_path` üzerinde çalıştığı için kendi `yayinlar.db` dosyam bozulmadan test edebiliyorum.

---

### Prompt 5 — Türkçe `İMMORTAL` Arama Hatasının Çözülmesi
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amacım:** İlk `pytest -v` denemesinde takılan `test_t7_arama_buyuk_kucuk_harf_duyarsiz` testindeki hatayı bulup düzeltmek.
- **Prompt metni:**
  > pytest -v çalıştırıldığında 17 test geçti ancak test_t7_arama_buyuk_kucuk_harf_duyarsiz testinde GET /api/yayinlar?q=İMMORTAL isteği 1 yerine 0 kayıt döndürdü. Kayıt başlığı "Valorant ranked, Immortal'a çıkıyoruz". Bu hatanın sebebini bul, veritabanındaki orijinal metni bozmadan sadece arama karşılaştırmasında düzeltecek şekilde db.py dosyasını güncelle ve yeniden test et.
- **Gelen yanıtın özeti:** Eski fonksiyonda `İ` harfi `i` olurken `I` harfi `ı` olduğu için `"immortal"` ve `"ımmortal"` birbirini tutmuyordu. `db.py` içindeki fonksiyon `arama_normalize` olarak değiştirildi ve karşılaştırma sırasında `I`, `İ` ve `ı` harfleri hep `i` yapıldı. Ardından `ÇIKIYORUZ` araması da teste eklendi ve yeniden çalıştırıldığında 18 testin tamamı geçti.
- **Kararım ve nedeni:** Kullandım. Oyun başlıklarında Türkçe ve İngilizce kelimeler bir arada geçiyor (`"Valorant ranked, Immortal'a çıkıyoruz"` gibi). Veritabanındaki gerçek başlığı değiştirmeden sadece arama sırasında bu dönüşümü yapmak sorunu temiz çözdü.

---

## Kod Açıklamaları (Kendi Sözlerimle)

### 1. Yeni Yayın Ekleme — `POST /api/yayinlar` (`app.py`)

```python
@flask_app.post("/api/yayinlar")
def yayin_ekle():
    veri, govde_hatasi = json_govdesi_al()
    if govde_hatasi:
        return jsonify({"hata": govde_hatasi}), 400
    temiz_veri, dogrulama_hatasi = yayin_verisini_dogrula(veri)
    if dogrulama_hatasi:
        return jsonify({"hata": dogrulama_hatasi}), 400
    yeni_kayit = db.yayin_olustur(temiz_veri, db_yolu=mevcut_db_yolu())
    return jsonify(yeni_kayit), 201
```

Bu fonksiyon yeni bir yayın eklerken gelen isteği sırayla kontrol ediyor. Önce `json_govdesi_al()` ile istek boş mu, JSON bozuk mu diye bakıyoruz; sorun varsa veritabanına hiç gitmeden `400` hata mesajı dönüyor. Sonra `yayin_verisini_dogrula(veri)` ile zorunlu alanlar (`baslik`, `yayinci`, `oyun`) ve sayı sınırları kontrol ediliyor; eksik ya da hatalı bir alan varsa yine `400` dönüyor. Her şey düzgünse kayıt `db.yayin_olustur(...)` ile SQLite'a ekleniyor ve `id` ile oluşturulma tarihiyle birlikte `201` koduyla geri dönüyor.

---

### 2. Sayı Kontrolü ve Arama Sorgusu (`app.py` ve `db.py`)

**Sayı kontrolü (`app.py` — `tam_sayi_dogrula`):**

```python
def tam_sayi_dogrula(deger, alan_adi, alt_sinir, ust_sinir):
    """Verilen değerin belirtilen aralıkta gerçek bir tam sayı olup olmadığını denetler."""
    if isinstance(deger, bool) or not isinstance(deger, int):
        return None, f"'{alan_adi}' alanı tam sayı olmalıdır"
    if deger < alt_sinir or deger > ust_sinir:
        return None, f"'{alan_adi}' alanı {alt_sinir} ile {ust_sinir} arasında olmalıdır"
    return deger, None
```

Burada `izleyici_sayisi` ve `yayin_yili` alanlarını kontrol ediyoruz. Python'da `bool` aslında `int` türünden türediği için sadece `isinstance(deger, int)` yazsak `true` gönderildiğinde `1` diye kabul edilirdi. Baştaki `isinstance(deger, bool)` şartı bunu engelliyor. İkinci `if` de sayının belirlediğimiz aralıkta (`izleyici_sayisi` için 0–1.000.000, `yayin_yili` için 2010–güncel yıl) olup olmadığına bakıyor.

**Arama sorgusu (`db.py` — `yayinlari_listele`):**

```python
if temiz_arama:
    desen = f"%{arama_normalize(temiz_arama)}%"
    satirlar = baglanti.execute(
        """
        SELECT id, baslik, yayinci, oyun, izleyici_sayisi,
               canli_mi, yayin_yili, olusturma
        FROM yayin
        WHERE TR_LOWER(baslik) LIKE ?
        ORDER BY id ASC
        """,
        (desen,),
    ).fetchall()
```

Kullanıcı `?q=` ile arama yaptığında bu sorgu çalışıyor. Aranan kelimeyi metin birleştirme ile doğrudan SQL içine yazmadık, `?` ile parametre olarak gönderdik ki SQL injection sorunu olmasın. `TR_LOWER` ise `db.py` içinde SQLite'a eklediğimiz küçük bir yardımcı fonksiyon; `arama_normalize` sayesinde başlık ve aranan kelime karşılaştırmada aynı formata çevriliyor ve büyük/küçük harf ya da `I/İ/ı` farkı yüzünden kayıt kaçırılmıyor. Veritabanındaki asıl başlık ise değişmeden kalıyor.
