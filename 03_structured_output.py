"""Gemini'nin değerlendirmesini JSON olarak al ve puanları kontrol et."""
import json
from pathlib import Path

from gemini import MODEL, geminiye_sor
from ornek_soru import mesajlari_hazirla
from degerlendirme import SEMA, sonucu_oku


def dene():
    # Önceki deneydeki mesajları koru, yalnızca yanıt şemasını ekle.
    sistem, mesaj = mesajlari_hazirla(few_shot=True)
    yanit = geminiye_sor(mesaj, sistem_promptu=sistem, sema=SEMA)

    # Hatalı bir sonuç gelirse de incelemek için ham yanıtı sakla.
    kayit = {
        "model": MODEL, "teknik": "Few-shot + Structured Output",
        "sistem_promptu": sistem, "prompt": mesaj, "sema": SEMA, "yanit": yanit,
    }
    klasor = Path(__file__).parent / "test_sonuclari"
    klasor.mkdir(exist_ok=True)
    with (klasor / "05_structured_output.jsonl").open("a", encoding="utf-8") as dosya:
        dosya.write(json.dumps(kayit, ensure_ascii=False) + "\n")

    sonuc = sonucu_oku(yanit)
    print(f"Toplam puan  {sonuc['toplam_puan']}/4")
    for olcut in sonuc["olcutler"]:
        print(olcut["puan"], olcut["gerekce"])
    print(sonuc["takip_sorusu"])


if __name__ == "__main__":
    dene()
