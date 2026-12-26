"""mteam Yayın REST API — Flask uygulaması, doğrulama kuralları ve endpoint'ler."""

from datetime import datetime
import sqlite3

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

import db

API_ADI = "mteam Yayın REST API"
API_SURUM = "1.0.0"
MIN_YAYIN_YILI = 2010
MAKS_IZLEYICI_SAYISI = 1_000_000


def endpoint_listesi():
    """Ana ekranda gösterilecek endpoint tanımlarını döndürür."""
    return [
        {
            "yontem": "GET",
            "yol": "/",
            "aciklama": "API tanıtımı ve endpoint listesi (ana ekran)",
            "basari_kodu": 200,
        },
        {
            "yontem": "GET",
            "yol": "/api/yayinlar",
            "aciklama": "Tüm yayın kayıtlarını listeler; ?q= parametresi ile başlıkta arama yapar",
            "basari_kodu": 200,
        },
        {
            "yontem": "GET",
            "yol": "/api/yayinlar/<id>",
            "aciklama": "Belirtilen id değerine sahip tek bir yayın kaydını getirir",
            "basari_kodu": 200,
        },
        {
            "yontem": "POST",
            "yol": "/api/yayinlar",
            "aciklama": "Yeni bir oyun yayını kaydı oluşturur",
            "basari_kodu": 201,
        },
        {
            "yontem": "PUT",
            "yol": "/api/yayinlar/<id>",
            "aciklama": "Mevcut bir yayın kaydını günceller",
            "basari_kodu": 200,
        },
        {
            "yontem": "DELETE",
            "yol": "/api/yayinlar/<id>",
            "aciklama": "Belirtilen id değerine sahip yayın kaydını siler",
            "basari_kodu": 204,
        },
    ]


def metin_alani_dogrula(veri, alan_adi, maks_uzunluk, etiket):
    """Zorunlu metin alanını tür, boşluk ve karakter sınırı açısından doğrular."""
    if alan_adi not in veri:
        return None, f"'{alan_adi}' alanı zorunludur"
    deger = veri[alan_adi]
    if not isinstance(deger, str):
        return None, f"'{alan_adi}' alanı metin (string) olmalıdır"
    temiz = deger.strip()
    if not temiz:
        return None, f"'{alan_adi}' alanı boş bırakılamaz"
    if len(temiz) > maks_uzunluk:
        return None, f"{etiket} en fazla {maks_uzunluk} karakter olabilir"
    return temiz, None


def tam_sayi_dogrula(deger, alan_adi, alt_sinir, ust_sinir):
    """Verilen değerin belirtilen aralıkta gerçek bir tam sayı olup olmadığını denetler."""
    if isinstance(deger, bool) or not isinstance(deger, int):
        return None, f"'{alan_adi}' alanı tam sayı olmalıdır"
    if deger < alt_sinir or deger > ust_sinir:
        return None, f"'{alan_adi}' alanı {alt_sinir} ile {ust_sinir} arasında olmalıdır"
    return deger, None


def canli_durumu_dogrula(deger):
    """canli_mi alanını boolean veya 0/1 olarak doğrular."""
    if isinstance(deger, bool):
        return deger, None
    if isinstance(deger, int) and deger in (0, 1):
        return bool(deger), None
    return None, "'canli_mi' alanı true/false veya 0/1 olmalıdır"


def json_govdesi_al():
    """İstek gövdesinden geçerli bir JSON nesnesi (dict) okur."""
    ham_govde = request.get_data(as_text=True)
    if not ham_govde or not ham_govde.strip():
        return None, "İstek gövdesi boş olamaz; geçerli bir JSON nesnesi gönderin"
    veri = request.get_json(silent=True, force=True)
    if veri is None:
        return None, "Geçersiz JSON gövdesi gönderildi"
    if not isinstance(veri, dict):
        return None, "JSON gövdesi bir nesne (object) olmalıdır"
    return veri, None


def yayin_verisini_dogrula(veri, mevcut_kayit=None):
    """POST (yeni kayıt) veya PUT (güncelleme) için yayın verilerini doğrular."""
    if mevcut_kayit is not None and not veri:
        return None, "Güncellemek için en az bir alan gönderilmelidir"

    guncel_yil = datetime.now().year
    sonuc = {}

    # Zorunlu metin alanları
    metin_kurallari = [
        ("baslik", 200, "Yayın başlığı"),
        ("yayinci", 100, "Yayıncı adı"),
        ("oyun", 100, "Oyun adı"),
    ]
    for alan, maks_uzunluk, etiket in metin_kurallari:
        if mevcut_kayit is not None and alan not in veri:
            sonuc[alan] = mevcut_kayit[alan]
            continue
        temiz, hata = metin_alani_dogrula(veri, alan, maks_uzunluk, etiket)
        if hata:
            return None, hata
        sonuc[alan] = temiz

    # İsteğe bağlı izleyici_sayisi alanı
    if "izleyici_sayisi" in veri:
        izleyici, hata = tam_sayi_dogrula(
            veri["izleyici_sayisi"], "izleyici_sayisi", 0, MAKS_IZLEYICI_SAYISI
        )
        if hata:
            return None, hata
        sonuc["izleyici_sayisi"] = izleyici
    elif mevcut_kayit is not None:
        sonuc["izleyici_sayisi"] = mevcut_kayit["izleyici_sayisi"]
    else:
        sonuc["izleyici_sayisi"] = 0

    # İsteğe bağlı canli_mi alanı
    if "canli_mi" in veri:
        canli, hata = canli_durumu_dogrula(veri["canli_mi"])
        if hata:
            return None, hata
        sonuc["canli_mi"] = canli
    elif mevcut_kayit is not None:
        sonuc["canli_mi"] = mevcut_kayit["canli_mi"]
    else:
        sonuc["canli_mi"] = True

    # İsteğe bağlı yayin_yili alanı
    if "yayin_yili" in veri:
        if veri["yayin_yili"] is None:
            sonuc["yayin_yili"] = None
        else:
            yil, hata = tam_sayi_dogrula(
                veri["yayin_yili"], "yayin_yili", MIN_YAYIN_YILI, guncel_yil
            )
            if hata:
                return None, hata
            sonuc["yayin_yili"] = yil
    elif mevcut_kayit is not None:
        sonuc["yayin_yili"] = mevcut_kayit["yayin_yili"]
    else:
        sonuc["yayin_yili"] = None

    return sonuc, None


def uygulama_olustur(test_config=None):
    """Flask uygulamasını yapılandırır, veritabanını hazırlar ve rotaları kaydeder."""
    flask_app = Flask(__name__)
    flask_app.json.ensure_ascii = False
    flask_app.config["DB_PATH"] = None

    if test_config:
        flask_app.config.update(test_config)

    db.veritabanini_hazirla(flask_app.config["DB_PATH"])

    def mevcut_db_yolu():
        return flask_app.config.get("DB_PATH")

    @flask_app.errorhandler(404)
    def bulunamadi_hatasi(_hata):
        return jsonify({"hata": "İstenen kaynak veya adres bulunamadı"}), 404

    @flask_app.errorhandler(405)
    def yontem_izni_hatasi(_hata):
        return jsonify({"hata": "Bu adres için kullanılan HTTP yöntemi desteklenmiyor"}), 405

    @flask_app.errorhandler(sqlite3.Error)
    def veritabani_hatasi(_hata):
        return jsonify({"hata": "Veritabanı işlemi sırasında beklenmeyen bir hata oluştu"}), 500

    @flask_app.errorhandler(Exception)
    def genel_hata_yoneticisi(hata):
        if isinstance(hata, HTTPException):
            return jsonify({"hata": hata.description}), hata.code
        flask_app.logger.exception("Beklenmeyen sunucu hatası: %s", hata)
        return jsonify({"hata": "Sunucuda beklenmeyen bir hata oluştu"}), 500

    @flask_app.get("/")
    def ana_ekran():
        return jsonify({
            "api_adi": API_ADI,
            "surum": API_SURUM,
            "aciklama": (
                "Oyun meraklıları ve topluluk yayıncılarının mteam platformundaki "
                "oyun yayınlarını HTTP üzerinden yönetebilmesi için geliştirilmiş REST API."
            ),
            "kaynak": "yayin",
            "endpoints": endpoint_listesi(),
        }), 200

    @flask_app.get("/api/yayinlar")
    def yayin_listesi():
        arama = request.args.get("q", "")
        kayitlar = db.yayinlari_listele(arama=arama, db_yolu=mevcut_db_yolu())
        return jsonify(kayitlar), 200

    @flask_app.get("/api/yayinlar/<int:yayin_id>")
    def yayin_detay(yayin_id):
        kayit = db.yayin_getir(yayin_id, db_yolu=mevcut_db_yolu())
        if kayit is None:
            return jsonify({"hata": f"{yayin_id} numaralı yayın bulunamadı"}), 404
        return jsonify(kayit), 200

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

    @flask_app.put("/api/yayinlar/<int:yayin_id>")
    def yayin_duzenle(yayin_id):
        mevcut = db.yayin_getir(yayin_id, db_yolu=mevcut_db_yolu())
        if mevcut is None:
            return jsonify({"hata": f"{yayin_id} numaralı yayın bulunamadı"}), 404
        veri, govde_hatasi = json_govdesi_al()
        if govde_hatasi:
            return jsonify({"hata": govde_hatasi}), 400
        temiz_veri, dogrulama_hatasi = yayin_verisini_dogrula(veri, mevcut_kayit=mevcut)
        if dogrulama_hatasi:
            return jsonify({"hata": dogrulama_hatasi}), 400
        guncel_kayit = db.yayin_guncelle(yayin_id, temiz_veri, db_yolu=mevcut_db_yolu())
        return jsonify(guncel_kayit), 200

    @flask_app.delete("/api/yayinlar/<int:yayin_id>")
    def yayin_kaldir(yayin_id):
        silindi = db.yayin_sil(yayin_id, db_yolu=mevcut_db_yolu())
        if not silindi:
            return jsonify({"hata": f"{yayin_id} numaralı yayın bulunamadı"}), 404
        return "", 204

    return flask_app


app = uygulama_olustur()

if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
