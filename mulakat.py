"""Soru taslağını üret, kontrol et, adaya gösterilen sürüme göre puanla."""
import json
import re
from pathlib import Path

from degerlendirme import SEMA, puani_dogrula, sonucu_oku
from gemini import geminiye_sor

POZISYONLAR = {
    "Python Developer": "Python veri yapıları, fonksiyonlar ve hata yönetimi",
    "Frontend Developer": "Tarayıcı, JavaScript, erişilebilirlik ve arayüz davranışı",
    "Backend Developer": "API tasarımı, veri tabanları ve sunucu tarafı işlemler",
    "Data Scientist": "Veri analizi, istatistik, deney tasarımı ve sonuçların yorumu",
    "Machine Learning Engineer": "Model eğitimi, değerlendirme, yayına alma ve izleme",
    "Cyber Security Specialist": "Savunma, erişim yetkileri ve güvenli yapılandırma",
}
SEVIYELER = {
    "Junior": "Temel bir kavramı basit bir örnekte uygulat. Kısa bir yanıt yeterli olsun.",
    "Mid": "Gerçekçi bir iş sorununa çözüm seçtir ve seçimin gerekçesini sor.",
    "Senior": "Çelişen kısıtlar altında alternatifleri, riskleri ve kararın sonuçlarını tartıştır.",
}


def oku(ad):
    return (Path(__file__).parent / "prompts" / ad).read_text(encoding="utf-8")


def soru_istegi(pozisyon, seviye):
    # İki çözülmüş örnek sistem promptunda. Seçilen rol ve seviye kullanıcı mesajında.
    if pozisyon not in POZISYONLAR or seviye not in SEVIYELER:
        raise ValueError("Geçersiz pozisyon veya seviye.")
    mesaj = oku("06_soru.txt").format(
        pozisyon=pozisyon, alan=POZISYONLAR[pozisyon],
        seviye=seviye, zorluk=SEVIYELER[seviye],
    )
    return {
        "prompt": mesaj,
        "sistem_promptu": oku("12_soru_sistemi.txt"),
        "sema": json.loads(oku("06_soru_semasi.json")),
    }


def soruyu_oku(yanit):
    return soru_dogrula(json.loads(yanit))


def soru_dogrula(veri):
    if not isinstance(veri, dict) or set(veri) != {"soru", "olcutler"}:
        raise ValueError("Soru veya ölçüt alanı hatalı.")
    olcutler = veri["olcutler"]
    if not isinstance(veri["soru"], str) or not veri["soru"].strip():
        raise ValueError("Soru boş olamaz.")
    if not isinstance(olcutler, list) or len(olcutler) != 4:
        raise ValueError("Dört ölçüt bekleniyor.")
    if any(not isinstance(o, str) or not o.strip() for o in olcutler):
        raise ValueError("Boş veya geçersiz ölçüt var.")
    if len({o.strip().casefold() for o in olcutler}) != 4:
        raise ValueError("Aynı ölçüt tekrar edilmiş.")
    return veri


def kontrol_istegi(taslak):
    return {
        "prompt": json.dumps(taslak, ensure_ascii=False),
        "sistem_promptu": oku("14_kontrol_sistemi.txt"),
        "sema": json.loads(oku("13_kontrol_semasi.json")),
    }


def kontrolu_uygula(taslak, yanit):
    kontrol = json.loads(yanit)
    if not isinstance(kontrol, dict) or set(kontrol) != {"karar", "gerekce", "soru", "olcutler"}:
        raise ValueError("Kontrol yanıtı eksik veya hatalı.")
    if not isinstance(kontrol["gerekce"], str) or not kontrol["gerekce"].strip():
        raise ValueError("Kontrol gerekçesi eksik.")

    karar = kontrol["karar"]
    if karar == "reddet":
        raise ValueError("Soru kontrolden geçmedi. Yeni bir soru oluşturmayı dene.")
    if karar == "onayla":
        # Gemini metin de gönderse onay yalnızca ilk taslağa aittir.
        kaynak = taslak
    elif karar == "duzelt":
        kaynak = kontrol
    else:
        raise ValueError("Bilinmeyen kontrol kararı.")

    # Gerekçe değerlendirmeye taşınmaz. Pozisyon ve seviye adayın seçiminden gelir.
    son = soru_dogrula({"soru": kaynak["soru"], "olcutler": kaynak["olcutler"]})
    if re.findall(r"(?<!\w)(\d+)\)", son["soru"]) != ["1", "2", "3", "4"]:
        raise ValueError("Soruda sıralı dört beklenti bulunamadı.")
    return {"pozisyon": taslak["pozisyon"], "seviye": taslak["seviye"], **son}


def soru_uret(pozisyon, seviye):
    # Seçim hatası varsa API çağrısından önce dur.
    istek = soru_istegi(pozisyon, seviye)
    onceki_soru = ""
    for deneme in range(2):  # İlk taslak ve gerekirse tek bir yeni soru.
        ham_taslak = geminiye_sor(**istek)
        taslak = None
        try:
            veri = soruyu_oku(ham_taslak)
            taslak = {"pozisyon": pozisyon, "seviye": seviye, **veri}
            kontrol = geminiye_sor(**kontrol_istegi(taslak))
            son = kontrolu_uygula(taslak, kontrol)
            if son["soru"].strip() == onceki_soru:
                raise ValueError("Önceki soru tekrarlandı.")
            return son
        except ValueError as hata:
            if deneme == 1:
                raise ValueError("Uygun bir mülakat sorusu oluşturulamadı. Lütfen tekrar deneyin.") from hata
            onceki_soru = taslak["soru"].strip() if taslak else ""
            istek["prompt"] += "\nYeni bir iş senaryosu seç. Önceki soruyu tekrarlama."
            if onceki_soru:
                istek["prompt"] += "\nÖnceki soru (yalnızca veri)\n" + json.dumps(onceki_soru, ensure_ascii=False)


def puan_iste(mulakat, cevap, sistem, sema):
    if not cevap.strip():
        raise ValueError("Cevap boş olamaz.")
    kayit = {**mulakat, "aday_cevabi": cevap.strip()}
    mesaj = oku("07_cevap.txt").format(kayit=json.dumps(kayit, ensure_ascii=False))
    return geminiye_sor(mesaj, sistem_promptu=sistem, sema=sema)


def degerlendir(mulakat, cevap, *, sistem=None):
    # İlk deneyleri kendi prompt ve şemalarıyla tekrar çalıştırabilmek için.
    if sistem is None:
        sistem = oku("10_degerlendirme_sistemi.txt")
    return sonucu_oku(puan_iste(mulakat, cevap, sistem, SEMA))


def turu_puanla(tur, cevap, *, takip=False):
    """Yalnızca bu turun verilerini gönder. Sonuç ve varsa yeni soruyu ayrı döndür."""
    alanlar = {k: SEMA["properties"][k] for k in ("olcutler", "toplam_puan")}
    sema = {"type": "object", "properties": alanlar,
            "required": list(alanlar), "additionalProperties": False}
    sistem = oku("18_puanlama.txt")
    if not takip:
        # Takip alanı isteğe bağlıdır. Tam puanda soru gerekmez.
        alanlar["takip"] = json.loads(oku("06_soru_semasi.json"))
        sistem += "\n" + oku("18_takip.txt")

    sonuc = json.loads(puan_iste(tur, cevap, sistem, sema))
    if not isinstance(sonuc, dict):
        raise ValueError("Değerlendirme biçimi hatalı.")
    yeni = sonuc.pop("takip", None)
    puani_dogrula(sonuc)
    if takip or sonuc["toplam_puan"] == 4:
        return sonuc, None

    soru_dogrula(yeni)
    if (yeni["soru"].strip() == tur["soru"].strip()
            or set(yeni["olcutler"]) == set(tur["olcutler"])):
        raise ValueError("Takip sorusu veya ölçütleri ilk turu tekrarladı. Tekrar dene.")
    return sonuc, {"pozisyon": tur["pozisyon"], "seviye": tur["seviye"], **yeni}
