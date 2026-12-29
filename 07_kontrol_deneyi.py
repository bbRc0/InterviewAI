"""Aynı üç taslağı tekrar üretmeden kontrol aşamasını dene."""
import argparse
import json
from pathlib import Path

from gemini import MODEL, geminiye_sor
from mulakat import kontrol_istegi, kontrolu_uygula, oku, soruyu_oku

KLASOR = Path(__file__).parent / "test_sonuclari"
ROLLER = ("Python Developer", "Frontend Developer", "Machine Learning Engineer")


def dene(canli=False, ilk=False):
    kaynak = KLASOR / "12_kriterler.jsonl"
    hedef = KLASOR / ("13_kontrol.jsonl" if ilk else "14_kontrol.jsonl")
    kayitlar = []
    if hedef.exists():
        kayitlar = [json.loads(s) for s in hedef.read_text(encoding="utf-8").splitlines()]

    for satir in kaynak.read_text(encoding="utf-8").splitlines():
        eski = json.loads(satir)
        if eski["pozisyon"] not in ROLLER:
            continue
        taslak = {"pozisyon": eski["pozisyon"], "seviye": eski["seviye"],
                  **soruyu_oku(eski["yanit"])}
        istek = kontrol_istegi(taslak)
        if ilk:
            istek["sistem_promptu"] = oku("13_kontrol_sistemi.txt")
        print(taslak["pozisyon"], flush=True)
        kayit = next((k for k in kayitlar if k["istek"] == istek and k["model"] == MODEL), None)
        if kayit is None:
            if not canli:
                print("Kayıt yok.")
                continue
            yanit = geminiye_sor(**istek)
            kayit = {"model": MODEL, "istek": istek, "yanit": yanit}
            with hedef.open("a", encoding="utf-8") as f:
                f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        print(kayit["yanit"], flush=True)
        try:
            kontrolu_uygula(taslak, kayit["yanit"])
        except ValueError as hata:
            print("Adaya gösterilmedi.", hata)


if __name__ == "__main__":
    komut = argparse.ArgumentParser()
    komut.add_argument("--canli", action="store_true", help="Yalnızca eksik kayıtları tamamla.")
    komut.add_argument("--ilk", action="store_true", help="Örneksiz ilk kontrolü göster.")
    args = komut.parse_args()
    dene(args.canli, args.ilk)
