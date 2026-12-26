# Yapay Zekâ Kullanım Kaydı (AI_NOTLARI.md)

- **Öğrenci:** Melike Şentürk (25015221048)
- **Ders:** BPR281 – Python Programlama (Final Projesi)
- **Kullanılan araç:** Antigravity (yapay zekâ kodlama asistanı)
- **Proje konusu:** mteam Yayın REST API (`yayin` kaynağı)

---

## Prompt Kayıtları (Tam Metin)

### Prompt 1 — Plan ve Endpoint Tasarımı
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amaç:** BPR201 finalinde yapılan `mteam` oyun ve yayın sitesinin konusunu BPR281 şartnamesine uygun bir REST API yapısına dönüştürmek, kaynak tablosunu ve endpoint'leri planlamak.
- **Promptun tam metni:**
  > askım hoca pyhton ödevi olarak böyle bir şey istiyor bende stream tarzı oyun sitesi yapmıştım konusu o olan bir final ödevi yapabilir miyiz
  >
  > [Ek olarak BPR281_Final_Projesi_Sartname.pdf dosyası ve önceki projenin yolu `c:\Users\melik\Desktop\oyun-sitesi`, ad-soyad `Melike Şentürk`, öğrenci numarası `25015221048` paylaşıldı.]
- **Alınan yanıtın özeti:** `c:\Users\melik\Desktop\oyun-sitesi` klasöründeki `mteam` projesinin yayın (`streams`) ve oyun (`games`) yapısı incelendi. BPR281 için `Flask`, `sqlite3` ve `pytest` kullanan tek kaynaklı (`yayin`) bir REST API planlandı. Alanlar `id`, `baslik`, `yayinci`, `oyun`, `izleyici_sayisi`, `canli_mi`, `yayin_yili`, `olusturma` olarak; endpoint'ler `GET /`, `GET /api/yayinlar` (`?q=`), `GET /api/yayinlar/<id>`, `POST /api/yayinlar`, `PUT /api/yayinlar/<id>` ve `DELETE /api/yayinlar/<id>` olarak tasarlandı.
- **Karar ve gerekçesi:** **Kabul edildi.** Şartnamedeki tüm zorunlu kurallar (JSON yanıt, doğru HTTP durum kodları, `?q=` arama, basit ve anlaşılır dosya yapısı) eksiksiz karşılandığı ve önceki `mteam` projesindeki `GeceAvcisi`, `NisanciNova`, `PixelPusula` gibi gerçek tema verileriyle örtüştüğü için bu tasarım benimsendi. Kimlik doğrulama ve arayüz şartnamede zorunlu olmadığı için eklenmedi; böylece API sade tutuldu.

---

### Prompt 2 — Veritabanı Şeması ve SQLite Bağlantı Katmanı
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amaç:** `yayin` tablosunun SQL şemasını (`schema.sql`) ve SQLite bağlantı/CRUD işlemlerini (`db.py`) gerçek veriden izole edilebilir şekilde oluşturmak.
- **Promptun tam metni:**
  > BPR281 şartnamesine uygun olarak mteam Yayın REST API için schema.sql ve db.py dosyalarını hazırla. SQLite bağlantıları her işlemden sonra try/finally ile güvenli şekilde kapatılsın, parametreli sorgular kullanılsın, ?q= araması büyük/küçük harf ve Türkçe karakter duyarsız çalışsın ve pytest testlerinde gerçek yayinlar.db dosyasından ayrı bir test veritabanı yolu verilebilsin.
- **Alınan yanıtın özeti:** `schema.sql` içinde `id`, `baslik`, `yayinci`, `oyun`, `izleyici_sayisi`, `canli_mi` (`CHECK (canli_mi IN (0, 1))`), `yayin_yili` ve `olusturma` alanları tanımlandı. `db.py` içinde `baglanti_ac`, `veritabanini_hazirla`, `satiri_sozluge_cevir` ve CRUD fonksiyonları (`yayinlari_listele`, `yayin_getir`, `yayin_olustur`, `yayin_guncelle`, `yayin_sil`) yazıldı. Tüm bağlantılar `try/finally` ile kapatıldı ve `db_yolu` parametresi ile test veritabanı ayrımı sağlandı.
- **Karar ve gerekçesi:** **Değiştirilerek kabul edildi.** İlk sürümde `turkce_kucult` fonksiyonu İngilizce `I` harfini Türkçe `ı` harfine dönüştürüyordu. Daha sonra Prompt 5'teki test başarısızlığı üzerine bu fonksiyon `arama_normalize` olarak güncellenip `I`, `İ` ve `ı` karakterleri arama karşılaştırmasında dengelendi.

---

### Prompt 3 — Doğrulama Kuralları ve JSON Hata Yönetimi
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amaç:** `app.py` dosyasında tüm POST ve PUT isteklerini doğrulamak, bozuk JSON veya beklenmeyen hatalarda bile standart `{"hata": "..."}` JSON yanıtı döndürmek.
- **Promptun tam metni:**
  > Flask ile app.py dosyasını yaz. uygulama_olustur fabrika fonksiyonu kullansın, test_config ile ayrı DB_PATH alabilsin. baslik (maks 200), yayinci (maks 100) ve oyun (maks 100) POST'ta zorunlu ve boş olmayan string olsun. izleyici_sayisi 0 ile 1000000 arasında tam sayı, canli_mi bool veya 0/1, yayin_yili ise 2010 ile güncel yıl arasında tam sayı olarak doğrulansın. Python'da bool'un int alt sınıfı olduğu unutulmasın. Bozuk JSON, boş gövde ve hatalı alanlar 400; olmayan id 404; desteklenmeyen yöntem 405; beklenmeyen veritabanı ve sunucu hataları 500 JSON hatası döndürsün.
- **Alınan yanıtın özeti:** `metin_alani_dogrula`, `tam_sayi_dogrula`, `canli_durumu_dogrula`, `json_govdesi_al` ve `yayin_verisini_dogrula` yardımcı fonksiyonları yazıldı. `isinstance(deger, bool)` kontrolüyle `true`/`false` değerlerinin `izleyici_sayisi` veya `yayin_yili` olarak kabul edilmesi engellendi. `@errorhandler` fonksiyonları ile 404, 405, `sqlite3.Error` ve genel istisnalar `application/json` formatında yönetildi.
- **Karar ve gerekçesi:** **Kabul edildi.** Her doğrulama kuralı ayrı küçük fonksiyonlara bölündüğü için kodun okunabilirliği arttı ve sözlü savunmada anlatması kolay oldu. `PUT` işleminde gönderilmeyen alanların mevcut kayıttan korunması sayesinde tek alan güncelleme senaryosunda (T5) kayıt tutarlılığının bozulmaması sağlandı.

---

### Prompt 4 — Pytest Test Paketinin Yazılması (T1–T10 ve Ek Senaryolar)
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amaç:** Şartnamedeki T1–T10 test senaryolarının tamamını ve sınır durumlarını otomatik `pytest` testlerine dönüştürmek.
- **Promptun tam metni:**
  > tests/test_api.py dosyasını yaz. Her test tmp_path fixture'ı ile gerçek veritabanından ayrı geçici bir SQLite dosyası kullansın. Şartnamedeki T1'den T10'a kadar tüm senaryolar test fonksiyonu adlarında belirtilsin (test_t1_... ile test_t10_...). Ayrıca boş q parametresi, 200 karakteri aşan başlık, negatif izleyici sayısı, boolean tip reddi, geçersiz yıl, geçersiz canli_mi, olmayan id ile PUT/DELETE, boş/hatalı PUT gövdesi ve sayısal olmayan id / 405 JSON hata kontrolleri de eklensin.
- **Alınan yanıtın özeti:** `tests/test_api.py` içinde toplam 18 `pytest` testi yazıldı. `test_t8_yeniden_baslatma_sonrasi_kalicilik` testinde aynı geçici SQLite dosyasına bağlanan iki ayrı `uygulama_olustur` örneği kullanılarak sunucu yeniden başlatma kalıcılığı doğrulandı.
- **Karar ve gerekçesi:** **Kabul edildi.** Şartnamede en az 10 test istenirken 18 test ile hem zorunlu T1–T10 tablosu hem de doğrulama sınır durumları kapsandı. Ayrıca `tests/test_api.py` gerçek `yayinlar.db` dosyasına hiç dokunmadan çalıştığı için veri güvenliği korundu.

---

### Prompt 5 — Hata Ayıklama: Türkçe `İMMORTAL` Aramasının Eşleşmemesi
- **Tarih:** 2026-12-26
- **Kullanılan araç:** Antigravity
- **Amaç:** İlk `pytest -v` çalıştırmasında `test_t7_arama_buyuk_kucuk_harf_duyarsiz` testinin neden başarısız olduğunu bulmak ve çözmek.
- **Promptun tam metni:**
  > pytest -v çalıştırıldığında 17 test geçti ancak test_t7_arama_buyuk_kucuk_harf_duyarsiz testinde GET /api/yayinlar?q=İMMORTAL isteği 1 yerine 0 kayıt döndürdü. Kayıt başlığı "Valorant ranked, Immortal'a çıkıyoruz". Bu hatanın sebebini bul, veritabanındaki orijinal metni bozmadan sadece arama karşılaştırmasında düzeltecek şekilde db.py dosyasını güncelle ve yeniden test et.
- **Alınan yanıtın özeti:** İlk sürümdeki `turkce_kucult` fonksiyonu Türkçe `İ` harfini `i` yaparken İngilizce `I` harfini `ı` harfine çevirdiği için `"immortal"` ile `"ımmortal"` eşleşmiyordu. Fonksiyon `arama_normalize` olarak güncellenip `I`, `İ` ve `ı` karakterlerinin tamamı yalnızca arama karşılaştırmasında `i` harfine dönüştürüldü. `ÇIKIYORUZ` için de ek doğrulama satırı eklendi ve `pytest -v` yeniden çalıştırıldığında 18/18 test geçti.
- **Karar ve gerekçesi:** **Kabul edildi.** Oyun yayın başlıklarında hem Türkçe (`çıkıyoruz`) hem İngilizce (`Immortal`) kelimeler bir arada geçtiği için veriyi değiştirmeden yalnızca arama sırasında normalizasyon yapmak kullanıcı deneyimi ve veri bütünlüğü açısından en doğru çözüm oldu.

---

## Kod Açıklamaları (Kendi Sözlerimle)

### 1. Route Fonksiyonu Açıklaması — `POST /api/yayinlar` (`app.py`)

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

**Açıklama:** Bu fonksiyon istemciden gelen yeni yayın ekleme isteğini üç adımda işler. İlk olarak `json_govdesi_al()` çağrılır; eğer istek gövdesi boşsa, bozuk bir JSON gönderilmişse veya bir sözlük nesnesi (`{...}`) değilse işlem veritabanına gitmeden `400 Bad Request` ve `{"hata": "..."}` JSON mesajıyla durdurulur. İkinci adımda `yayin_verisini_dogrula(veri)` tüm alanları tek tek kontrol eder (örneğin `baslik` eksikse veya `izleyici_sayisi` negatifse yine `400` döner). Tüm kontroller geçilirse `db.yayin_olustur(...)` doğrulanmış veriyi SQLite'a ekler ve oluşturulan kaydı `id` ve `olusturma` zaman damgasıyla birlikte `201 Created` durum koduyla JSON olarak geri döndürür.

---

### 2. Doğrulama Koşulu ve SQL Sorgusu Açıklaması (`app.py` ve `db.py`)

**Doğrulama koşulu (`app.py` — `tam_sayi_dogrula`):**

```python
def tam_sayi_dogrula(deger, alan_adi, alt_sinir, ust_sinir):
    """Verilen değerin belirtilen aralıkta gerçek bir tam sayı olup olmadığını denetler."""
    if isinstance(deger, bool) or not isinstance(deger, int):
        return None, f"'{alan_adi}' alanı tam sayı olmalıdır"
    if deger < alt_sinir or deger > ust_sinir:
        return None, f"'{alan_adi}' alanı {alt_sinir} ile {ust_sinir} arasında olmalıdır"
    return deger, None
```

**Açıklama:** Bu koşul `izleyici_sayisi` ve `yayin_yili` gibi sayısal alanların güvenli olmasını sağlar. Python dilinde `bool` türü `int` türünün alt sınıfı olduğu için yalnızca `isinstance(deger, int)` yazsaydık istemcinin gönderdiği `true` değeri `1` gibi kabul edilecekti. İlk `if` satırındaki `isinstance(deger, bool)` kontrolü bu hatayı önler. İkinci `if` satırı ise sayının belirlenen mantıklı aralıkta (`izleyici_sayisi` için 0–1.000.000, `yayin_yili` için 2010–güncel yıl) olup olmadığını denetler; aralık dışındaysa açıklayıcı bir hata mesajı döndürür.

**SQL sorgusu (`db.py` — `yayinlari_listele`):**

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

**Açıklama:** Bu SQL sorgusu `?q=` arama parametresi dolu geldiğinde çalışır. Kullanıcının yazdığı arama metni doğrudan SQL cümlesine eklenmez; `?` yer tutucusu ile parametre olarak gönderildiği için SQL injection saldırılarına karşı korunur. `TR_LOWER` ise `db.py` içinde SQLite'a eklediğimiz özel Python fonksiyonudur (`arama_normalize`). Bu sayede hem veritabanındaki yayın başlığı hem aranan kelime karşılaştırma sırasında küçük harfe çevrilip `I/İ/ı` farkı dengelenir ve kayıtların orijinal metni bozulmadan doğru eşleşmeler bulunur.
