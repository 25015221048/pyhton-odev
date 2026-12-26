# mteam Yayın REST API (BPR281 Final Projesi)

## Projenin amacı

Oyun meraklıları ve topluluk yayıncılarının **mteam** platformundaki oyun yayınlarını HTTP üzerinden listeleyip arayabilmesi, yeni yayın ekleyebilmesi, güncelleyebilmesi ve silebilmesi için geliştirilmiş JSON tabanlı bir REST API'dir.

Bu proje, BPR201 finalinde geliştirilen **mteam** oyun ve topluluk yayın sitesinin tema ve alan yapısını REST API mimarisine taşır. Tarayıcı arayüzü yerine doğrudan HTTP istemcilerinin (`curl`, PowerShell `Invoke-RestMethod`, Postman vb.) kullanabileceği, SQLite'ta kalıcı veri saklayan ve `pytest` ile doğrulanan bir arka uç servisi sunar.

## Kaynak modeli (`yayin`)

| Alan | Tür | Kural |
| --- | --- | --- |
| `id` | `INTEGER` | Otomatik artan birincil anahtar |
| `baslik` | `TEXT` | Zorunlu, boş olamaz, en fazla 200 karakter |
| `yayinci` | `TEXT` | Zorunlu, boş olamaz, en fazla 100 karakter |
| `oyun` | `TEXT` | Zorunlu, boş olamaz, en fazla 100 karakter |
| `izleyici_sayisi` | `INTEGER` | İsteğe bağlı (varsayılan `0`); `0` ile `1000000` arasında tam sayı |
| `canli_mi` | `INTEGER` | İsteğe bağlı (varsayılan `true`); JSON'da `true`/`false` (veya `0`/`1`) olarak kabul edilir |
| `yayin_yili` | `INTEGER` | İsteğe bağlı (`null` olabilir); `2010` ile güncel yıl arasında tam sayı |
| `olusturma` | `TEXT` | Otomatik zaman damgası (`CURRENT_TIMESTAMP`) |

## Dosya yapısı

```text
25015221048_MELIKE_SENTURK/
├── app.py              # Flask uygulaması, doğrulama kuralları ve endpoint'ler
├── db.py               # SQLite bağlantısı, Türkçe arama fonksiyonu ve CRUD sorguları
├── schema.sql          # yayin tablosunun SQL şeması
├── seed.py             # İsteğe bağlı mteam örnek yayın verisi yükleyicisi
├── requirements.txt    # Python bağımlılıkları (Flask, pytest)
├── tests/
│   ├── __init__.py
│   └── test_api.py     # T1–T10 ve ek doğrulama testleri (18 pytest testi)
├── screenshots/        # GET /, POST 201, 400, 404 ve pytest ekran görüntüleri
├── README.md           # Proje dokümantasyonu
├── AI_NOTLARI.md       # Yapay zekâ kullanım kaydı ve kod açıklamaları
└── TEST_NOTLARI.md     # T1–T10 test tablosu ve pytest çıktısı
```

## Kurulum

Python 3.11 veya üzeri kurulu olmalıdır (bu proje Python 3.12 ile doğrulanmıştır).

Proje klasöründe terminal açarak sanal ortam oluşturun ve bağımlılıkları kurun:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Çalıştırma

Sunucuyu başlatmak için:

```powershell
python app.py
```

API varsayılan olarak `http://127.0.0.1:5000` adresinde çalışır. İlk açılışta `yayinlar.db` dosyası `schema.sql` kullanılarak otomatik olarak oluşturulur.

İsteğe bağlı olarak **mteam** temasındaki 5 örnek oyun yayınını eklemek için:

```powershell
python seed.py
```

## Testleri çalıştırma

Testler gerçek `yayinlar.db` dosyasından tamamen ayrı, her testte geçici olarak oluşturulan izole bir SQLite veritabanıyla (`tmp_path`) çalışır:

```powershell
pytest -v
```

## Endpoint tablosu

| Yöntem | Yol | Açıklama | Başarı kodu | Hata kodları |
| --- | --- | --- | --- | --- |
| `GET` | `/` | API tanıtımı ve endpoint listesi (ana ekran) | `200` | — |
| `GET` | `/api/yayinlar` | Tüm yayın kayıtları (dizi); `?q=` ile başlıkta arama | `200` | — |
| `GET` | `/api/yayinlar/<id>` | Belirtilen `id` değerine sahip tek yayın | `200` | `404` |
| `POST` | `/api/yayinlar` | Yeni yayın kaydı oluşturma | `201` | `400` |
| `PUT` | `/api/yayinlar/<id>` | Mevcut yayın kaydını güncelleme | `200` | `400`, `404` |
| `DELETE` | `/api/yayinlar/<id>` | Yayın kaydını silme | `204` | `404` |

## Örnek istekler (PowerShell)

```powershell
# Ana ekran (endpoint listesi)
curl.exe http://127.0.0.1:5000/

# Yeni yayın ekleme (201)
$govde = @{
    baslik          = "Valorant ranked, Immortal'a çıkıyoruz"
    yayinci         = "GeceAvcisi"
    oyun            = "Valorant"
    izleyici_sayisi = 120
    canli_mi        = $true
    yayin_yili      = 2026
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/yayinlar `
  -ContentType "application/json; charset=utf-8" `
  -Body ([System.Text.Encoding]::UTF8.GetBytes($govde))

# Başlıkta büyük/küçük harf duyarsız arama (200)
curl.exe "http://127.0.0.1:5000/api/yayinlar?q=vAlOrAnT"

# Mevcut yayını güncelleme (200)
Invoke-RestMethod -Method Put -Uri http://127.0.0.1:5000/api/yayinlar/1 `
  -ContentType "application/json; charset=utf-8" `
  -Body '{"yayinci":"NisanciNova"}'

# Yayın silme (204)
curl.exe -i -X DELETE http://127.0.0.1:5000/api/yayinlar/1
```

## Ekran görüntüleri

- `screenshots/01_get_ana_ekran.png` — `GET /` ana ekran yanıtı
- `screenshots/02_post_201.png` — `POST /api/yayinlar` ile `201 Created` yanıtı
- `screenshots/03_hata_400.png` — Eksik `baslik` ve bozuk JSON için `400 Bad Request` yanıtı
- `screenshots/04_hata_404.png` — `GET /api/yayinlar/9999` için `404 Not Found` yanıtı
- `screenshots/05_pytest_ciktisi.png` — `pytest -v` test çıktısı

## GitHub bağlantısı

GitHub repository bağlantısı: `[GitHub'a yüklendikten sonra repo adresi buraya eklenecek]`
