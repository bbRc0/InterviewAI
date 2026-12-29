"""Altı rol için gerçek istekleri ve Gemini'nin değiştirilmemiş yanıtlarını sakla."""
import argparse
import json
from pathlib import Path

from gemini import MODEL, geminiye_sor
from mulakat import oku, soru_istegi, soruyu_oku

SECIMLER = [
    ("Python Developer", "Junior"),
    ("Frontend Developer", "Junior"),
    ("Backend Developer", "Mid"),
    ("Data Scientist", "Mid"),
    ("Machine Learning Engineer", "Senior"),
    ("Cyber Security Specialist", "Senior"),
]


def dene(canli=False, ilk=False):
    ad = "11_kriterler.jsonl" if ilk else "12_kriterler.jsonl"
    yol = Path(__file__).parent / "test_sonuclari" / ad
    kayitlar = []
    if yol.exists():
        kayitlar = [json.loads(satir) for satir in yol.read_text(encoding="utf-8").splitlines()]

    for pozisyon, seviye in SECIMLER:
        istek = soru_istegi(pozisyon, seviye)
        if ilk:
            istek["sistem_promptu"] = oku("11_soru_sistemi.txt")
        print(f"\n{seviye} {pozisyon}", flush=True)
        kayit = next((k for k in kayitlar if k["istek"] == istek and k["model"] == MODEL), None)
        if kayit is None:
            if not canli:
                print("Bu istek için kayıt yok.")
                continue
            # Yanıtı biçim kontrolünden önce yaz. Hatalı çıktılar da kayıtta kalır.
            kayit = {"model": MODEL, "pozisyon": pozisyon, "seviye": seviye,
                     "istek": istek, "yanit": geminiye_sor(**istek)}
            yol.parent.mkdir(exist_ok=True)
            with yol.open("a", encoding="utf-8") as dosya:
                dosya.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        print(kayit["yanit"], flush=True)
        try:
            soruyu_oku(kayit["yanit"])
        except ValueError as hata:
            print("Biçim kontrolünden geçmedi.", hata)


if __name__ == "__main__":
    komut = argparse.ArgumentParser()
    komut.add_argument("--canli", action="store_true", help="Eksik kayıtlar için Gemini'ye istek gönder.")
    komut.add_argument("--ilk", action="store_true", help="İlk Few-shot sürümünü incele.")
    args = komut.parse_args()
    dene(args.canli, args.ilk)
