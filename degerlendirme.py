"""Puan ve JSON kontrolleri. Hem sabit hem üretilen sorularda kullanılır."""
import json
from pathlib import Path

PROMPTLAR = Path(__file__).parent / "prompts"
SEMA = json.loads((PROMPTLAR / "05_degerlendirme_semasi.json").read_text(encoding="utf-8"))


def puani_dogrula(sonuc):
    if not isinstance(sonuc, dict) or set(sonuc) != {"olcutler", "toplam_puan"}:
        raise ValueError("Değerlendirme alanları beklenen biçimde değil.")
    olcutler = sonuc["olcutler"]
    if not isinstance(olcutler, list) or len(olcutler) != 4:
        raise ValueError("Dört ölçüt bekleniyor.")

    toplam = 0
    for olcut in olcutler:
        if not isinstance(olcut, dict) or set(olcut) != {"puan", "gerekce"}:
            raise ValueError("Her ölçüt için puan ve gerekçe gerekli.")
        puan = olcut["puan"]
        if type(puan) is not int or puan not in (0, 1):
            raise ValueError("Ölçüt puanı 0 veya 1 olmalı.")
        if not isinstance(olcut["gerekce"], str) or not olcut["gerekce"].strip():
            raise ValueError("Gerekçe boş olamaz.")
        toplam += puan

    if type(sonuc["toplam_puan"]) is not int or sonuc["toplam_puan"] != toplam:
        raise ValueError("Toplam puan ölçütlerle uyuşmuyor.")


def sonucu_oku(yanit):
    # Önceki deneylerde takip sorusu her zaman bir metin olarak döner.
    sonuc = json.loads(yanit)
    if not isinstance(sonuc, dict) or set(sonuc) != set(SEMA["required"]):
        raise ValueError("Değerlendirme alanları beklenen biçimde değil.")
    puani_dogrula({k: sonuc[k] for k in ("olcutler", "toplam_puan")})
    soru = sonuc["takip_sorusu"]
    if not isinstance(soru, str) or not soru.strip():
        raise ValueError("Takip sorusu boş olamaz.")
    return sonuc
