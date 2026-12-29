"""Aynı sistem promptunu örneksiz veya üç çözülmüş örnekle dene."""
import argparse
import json
from pathlib import Path

from gemini import MODEL, geminiye_sor
from ornek_soru import mesajlari_hazirla

KLASOR = Path(__file__).parent


def dene(few_shot):
    sistem, mesaj = mesajlari_hazirla(few_shot)
    yanit = geminiye_sor(mesaj, sistem_promptu=sistem)
    print(yanit)

    kayit = {
        "model": MODEL,
        "teknik": "Few-shot" if few_shot else "Zero-shot",
        "sistem_promptu": sistem,
        "prompt": mesaj,
        "yanit": yanit,
    }
    klasor = KLASOR / "test_sonuclari"
    klasor.mkdir(exist_ok=True)
    ad = "04_few_shot" if few_shot else "03_sistem_zero_shot"
    with (klasor / f"{ad}.jsonl").open("a", encoding="utf-8") as dosya:
        dosya.write(json.dumps(kayit, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    komut = argparse.ArgumentParser()
    komut.add_argument("--few-shot", action="store_true", help="Üç örneği mesaja ekle.")
    dene(few_shot=komut.parse_args().few_shot)
