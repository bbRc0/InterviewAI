"""Terminalden bir mülakat turu başlat. Normal kullanımda cevaplar diske yazılmaz."""
from mulakat import POZISYONLAR, SEVIYELER, soru_uret, degerlendir


def sec(baslik, secenekler):
    print(baslik)
    adlar = list(secenekler)
    for i, ad in enumerate(adlar, 1):
        print(i, ad)
    while True:
        giris = input("Numara seç > ").strip()
        if giris in [str(i) for i in range(1, len(adlar) + 1)]:
            return adlar[int(giris) - 1]
        print("Listeden bir numara seç.")


def baslat():
    pozisyon = sec("Pozisyon", POZISYONLAR)
    seviye = sec("Seviye", SEVIYELER)
    print("Soru hazırlanıyor ve ölçütler kontrol ediliyor…")
    mulakat = soru_uret(pozisyon, seviye)
    print("\n", mulakat["soru"])
    print("Cevabın Gemini'ye gönderilir. Kişisel veya gizli bilgi paylaşma.")
    print("Cevabını veya kodunu yaz. Göndermek için ayrı bir satıra /bitir yaz.")
    satirlar = []
    while True:
        satir = input()
        if satir.strip() == "/bitir":
            cevap = "\n".join(satirlar).strip()
            if cevap:
                break
            print("Göndermeden önce bir cevap yaz.")
        else:
            satirlar.append(satir)

    sonuc = degerlendir(mulakat, cevap)
    print(f"\nToplam puan  {sonuc['toplam_puan']}/4")
    for olcut, karar in zip(mulakat["olcutler"], sonuc["olcutler"]):
        print(f"  {karar['puan']}/1  {olcut}")
        print("      ", karar["gerekce"])
    print("\nTakip sorusu")
    print(sonuc["takip_sorusu"])


if __name__ == "__main__":
    try:
        baslat()
    except (ValueError, RuntimeError, OSError) as hata:
        print(f"Mülakat tamamlanamadı. {hata}")
        raise SystemExit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nMülakat durduruldu.")
