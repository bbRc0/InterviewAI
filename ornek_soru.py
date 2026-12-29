"""Tüm denemelerde aynı kurgusal adayı değerlendiriyoruz."""

from pathlib import Path

PROMPTLAR = Path(__file__).parent / "prompts"
SORU = "Python’da list ile tuple arasındaki temel fark nedir? Her biri için bir kullanım örneği ver."
CEVAP = "List değiştirilebilir, tuple değiştirilemez. Alışveriş sepetindeki ürünleri listede tutarım."


def mesajlari_hazirla(few_shot):
    sistem = (PROMPTLAR / "sistem_promptu.txt").read_text(encoding="utf-8")
    sablon = (PROMPTLAR / "03_mulakat.txt").read_text(encoding="utf-8")

    ornekler = ""
    if few_shot:
        dosya = PROMPTLAR / "04_few_shot_ornekleri.txt"
        ornekler = dosya.read_text(encoding="utf-8").strip() + "\n\n"

    mesaj = sablon.format(soru=SORU, ornekler=ornekler, cevap=CEVAP)
    return sistem, mesaj
