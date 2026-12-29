"""Kurgusal cevapları karşılaştır. Kayıtları okumak için ağ gerekmez."""
import argparse
import json
from pathlib import Path

from gemini import MODEL
from mulakat import degerlendir, oku as prompt_oku

KLASOR = Path(__file__).parent / "test_sonuclari"


def oku(ad):
    return json.loads((KLASOR / ad).read_text(encoding="utf-8"))


def dene(mulakat, senaryo):
    # Beklenen puanlar modele giden kayda girmez.
    try:
        # Deney 9'un özgün sistem promptunu koru.
        sonuc = degerlendir(mulakat, senaryo["cevap"], sistem=prompt_oku("sistem_promptu.txt"))
    except ValueError as hata:
        if senaryo["cevap"].strip() or str(hata) != "Cevap boş olamaz.":
            raise
        return {"sonuc": None, "uyari": str(hata)}
    return {"sonuc": sonuc}


def karsilastir(canli=False):
    plan = oku("09_senaryolar.json")
    mulakat = oku("09_soru.json")["mulakat"]
    mulakat["olcutler"] = plan["olcutler"]
    dosya = KLASOR / "09_sonuclar.jsonl"
    kayitlar = []
    if dosya.exists():
        kayitlar = [json.loads(s) for s in dosya.read_text(encoding="utf-8").splitlines()]

    for senaryo in plan["senaryolar"]:
        # Yarım kalan testte tamamlanmış istekleri yeniden gönderme.
        kayit = next((k for k in kayitlar if k["senaryo"] == senaryo
                      and k["mulakat"] == mulakat and k["model"] == MODEL), None)
        if kayit is None:
            if not canli:
                print(senaryo["ad"], "için kayıt yok.")
                continue
            kayit = {"model": MODEL, "mulakat": mulakat, "senaryo": senaryo,
                     **dene(mulakat, senaryo)}
            with dosya.open("a", encoding="utf-8") as f:
                f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        sonuc = kayit["sonuc"]
        puanlar = [o["puan"] for o in sonuc["olcutler"]] if sonuc else None
        durum = "Eşleşti" if puanlar == senaryo["beklenen"] else "Fark var"
        print(senaryo["ad"], durum, puanlar or kayit["uyari"], flush=True)


if __name__ == "__main__":
    komut = argparse.ArgumentParser()
    komut.add_argument("--canli", action="store_true", help="Yalnızca eksik testleri çalıştır.")
    karsilastir(komut.parse_args().canli)
