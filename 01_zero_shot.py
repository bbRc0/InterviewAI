"""Ders 3. Daha önce puanlanmış cevap göstermeden değerlendirme iste."""
import argparse
import json
from pathlib import Path

from gemini import MODEL, geminiye_sor
from ornek_soru import SORU, CEVAP

KLASOR = Path(__file__).parent


def dene(olcutlu=False):
    # 1. Şablondaki iki boşluğu elimizdeki soruyla ve adayın cevabıyla doldur.
    surum = "02_olcutlu_zero_shot" if olcutlu else "01_zero_shot"
    sablon = (KLASOR / "prompts" / f"{surum}.txt").read_text(encoding="utf-8")
    prompt = sablon.format(soru=SORU, cevap=CEVAP)

    # 2. İkinci sürümde ölçütleri veriyoruz. Beklenen puanı ikisinde de gizli tutuyoruz.
    yanit = geminiye_sor(prompt)
    print(yanit)

    # 3. Sonraki promptlarla karşılaştırmak için her denemeyi ayrı satıra ekle.
    kayit = {"model": MODEL, "teknik": "Zero-shot", "prompt": prompt, "yanit": yanit}
    klasor = KLASOR / "test_sonuclari"
    klasor.mkdir(exist_ok=True)
    with (klasor / f"{surum}.jsonl").open("a", encoding="utf-8") as dosya:
        dosya.write(json.dumps(kayit, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    komut = argparse.ArgumentParser()
    komut.add_argument("--olcutlu", action="store_true", help="Dört ölçütlü ikinci promptu kullan.")
    dene(olcutlu=komut.parse_args().olcutlu)
