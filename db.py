"""mteam Yayın REST API — SQLite veritabanı bağlantısı ve CRUD işlemleri."""

import os
import sqlite3

VARSAYILAN_DB_YOLU = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "yayinlar.db")
)
SCHEMA_YOLU = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "schema.sql")
)


def arama_normalize(metin):
    """Arama karşılaştırmasında Türkçe karakterleri ve I/İ/ı farkını dengeler."""
    if metin is None:
        return ""
    donusum = str.maketrans({
        "İ": "i",
        "I": "i",
        "ı": "i",
        "Ş": "ş",
        "Ğ": "ğ",
        "Ü": "ü",
        "Ö": "ö",
        "Ç": "ç",
    })
    return str(metin).translate(donusum).lower()


def db_yolu_getir(db_yolu=None):
    """Kullanılacak SQLite dosya yolunu belirler."""
    if db_yolu:
        return db_yolu
    return os.environ.get("MTEAM_DB_PATH", VARSAYILAN_DB_YOLU)


def baglanti_ac(db_yolu=None):
    """SQLite bağlantısı açar, satır formatını sözlük benzeri yapar ve Türkçe fonksiyonu ekler."""
    hedef_yol = db_yolu_getir(db_yolu)
    ust_klasor = os.path.dirname(os.path.abspath(hedef_yol))
    if ust_klasor and not os.path.exists(ust_klasor):
        os.makedirs(ust_klasor, exist_ok=True)
    baglanti = sqlite3.connect(hedef_yol)
    baglanti.row_factory = sqlite3.Row
    baglanti.execute("PRAGMA foreign_keys = ON")
    baglanti.create_function("TR_LOWER", 1, arama_normalize)
    return baglanti


def veritabanini_hazirla(db_yolu=None):
    """schema.sql dosyasını çalıştırarak yayin tablosunu oluşturur."""
    with open(SCHEMA_YOLU, "r", encoding="utf-8") as schema_dosyasi:
        sql_kodu = schema_dosyasi.read()
    baglanti = baglanti_ac(db_yolu)
    try:
        baglanti.executescript(sql_kodu)
        baglanti.commit()
    finally:
        baglanti.close()


def satiri_sozluge_cevir(satir):
    """SQLite satır nesnesini API JSON çıktısına uygun sözlüğe çevirir."""
    return {
        "id": satir["id"],
        "baslik": satir["baslik"],
        "yayinci": satir["yayinci"],
        "oyun": satir["oyun"],
        "izleyici_sayisi": satir["izleyici_sayisi"],
        "canli_mi": bool(satir["canli_mi"]),
        "yayin_yili": satir["yayin_yili"],
        "olusturma": satir["olusturma"],
    }


def yayinlari_listele(arama=None, db_yolu=None):
    """Tüm yayınları listeler; arama parametresi doluysa başlıkta arar."""
    baglanti = baglanti_ac(db_yolu)
    try:
        temiz_arama = (arama or "").strip()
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
        else:
            satirlar = baglanti.execute(
                """
                SELECT id, baslik, yayinci, oyun, izleyici_sayisi,
                       canli_mi, yayin_yili, olusturma
                FROM yayin
                ORDER BY id ASC
                """
            ).fetchall()
        return [satiri_sozluge_cevir(satir) for satir in satirlar]
    finally:
        baglanti.close()


def yayin_getir(yayin_id, db_yolu=None):
    """Verilen id değerine sahip yayını döndürür; yoksa None döner."""
    baglanti = baglanti_ac(db_yolu)
    try:
        satir = baglanti.execute(
            """
            SELECT id, baslik, yayinci, oyun, izleyici_sayisi,
                   canli_mi, yayin_yili, olusturma
            FROM yayin
            WHERE id = ?
            """,
            (yayin_id,),
        ).fetchone()
        if satir is None:
            return None
        return satiri_sozluge_cevir(satir)
    finally:
        baglanti.close()


def yayin_olustur(veri, db_yolu=None):
    """Yeni bir yayın kaydı ekler ve oluşturulan kaydı döndürür."""
    baglanti = baglanti_ac(db_yolu)
    try:
        imlec = baglanti.execute(
            """
            INSERT INTO yayin (baslik, yayinci, oyun, izleyici_sayisi, canli_mi, yayin_yili)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                veri["baslik"],
                veri["yayinci"],
                veri["oyun"],
                veri["izleyici_sayisi"],
                1 if veri["canli_mi"] else 0,
                veri["yayin_yili"],
            ),
        )
        baglanti.commit()
        yeni_id = imlec.lastrowid
        satir = baglanti.execute(
            """
            SELECT id, baslik, yayinci, oyun, izleyici_sayisi,
                   canli_mi, yayin_yili, olusturma
            FROM yayin
            WHERE id = ?
            """,
            (yeni_id,),
        ).fetchone()
        return satiri_sozluge_cevir(satir)
    finally:
        baglanti.close()


def yayin_guncelle(yayin_id, veri, db_yolu=None):
    """Var olan bir yayını günceller ve güncel kaydı döndürür; yoksa None döner."""
    baglanti = baglanti_ac(db_yolu)
    try:
        imlec = baglanti.execute(
            """
            UPDATE yayin
            SET baslik = ?,
                yayinci = ?,
                oyun = ?,
                izleyici_sayisi = ?,
                canli_mi = ?,
                yayin_yili = ?
            WHERE id = ?
            """,
            (
                veri["baslik"],
                veri["yayinci"],
                veri["oyun"],
                veri["izleyici_sayisi"],
                1 if veri["canli_mi"] else 0,
                veri["yayin_yili"],
                yayin_id,
            ),
        )
        if imlec.rowcount == 0:
            return None
        baglanti.commit()
        satir = baglanti.execute(
            """
            SELECT id, baslik, yayinci, oyun, izleyici_sayisi,
                   canli_mi, yayin_yili, olusturma
            FROM yayin
            WHERE id = ?
            """,
            (yayin_id,),
        ).fetchone()
        return satiri_sozluge_cevir(satir)
    finally:
        baglanti.close()


def yayin_sil(yayin_id, db_yolu=None):
    """Verilen id değerine sahip yayını siler; silindiyse True, bulunamadıysa False döner."""
    baglanti = baglanti_ac(db_yolu)
    try:
        imlec = baglanti.execute("DELETE FROM yayin WHERE id = ?", (yayin_id,))
        baglanti.commit()
        return imlec.rowcount > 0
    finally:
        baglanti.close()
