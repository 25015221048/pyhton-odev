"""İsteğe bağlı örnek veri yükleyici (mteam temasından örnek yayın kayıtları)."""

import db

ORNEK_YAYINLAR = [
    {
        "baslik": "Valorant ranked, Immortal'a çıkıyoruz",
        "yayinci": "GeceAvcisi",
        "oyun": "Valorant",
        "izleyici_sayisi": 120,
        "canli_mi": True,
        "yayin_yili": 2026,
    },
    {
        "baslik": "CS2 bugün sıkı taktiklerle",
        "yayinci": "NisanciNova",
        "oyun": "Counter-Strike 2",
        "izleyici_sayisi": 193,
        "canli_mi": True,
        "yayin_yili": 2026,
    },
    {
        "baslik": "Genshin dünyasında efsane keşif",
        "yayinci": "GeceAvcisi",
        "oyun": "Genshin Impact",
        "izleyici_sayisi": 266,
        "canli_mi": True,
        "yayin_yili": 2025,
    },
    {
        "baslik": "LoL taktik analizi ve canlı oyun",
        "yayinci": "MorHarf",
        "oyun": "League of Legends",
        "izleyici_sayisi": 339,
        "canli_mi": False,
        "yayin_yili": 2025,
    },
    {
        "baslik": "Minecraft ile dev kale yapıyoruz",
        "yayinci": "PixelPusula",
        "oyun": "Minecraft",
        "izleyici_sayisi": 412,
        "canli_mi": True,
        "yayin_yili": 2026,
    },
]


def ornek_verileri_yukle(db_yolu=None):
    """Tablo boşsa mteam örnek yayın kayıtlarını veritabanına ekler."""
    db.veritabanini_hazirla(db_yolu)
    mevcut = db.yayinlari_listele(db_yolu=db_yolu)
    if mevcut:
        print(f"Veritabanında zaten {len(mevcut)} kayıt var; yeni kayıt eklenmedi.")
        return
    for kayit in ORNEK_YAYINLAR:
        db.yayin_olustur(kayit, db_yolu=db_yolu)
    print(f"{len(ORNEK_YAYINLAR)} örnek yayın kaydı eklendi.")


if __name__ == "__main__":
    ornek_verileri_yukle()
