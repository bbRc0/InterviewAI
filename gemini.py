"""Gemini ile iletişim. Anahtar yalnızca Google'a giden istek başlığında kullanılır."""
import http.client
import json
import os
import time
import tomllib
from pathlib import Path

MODEL = "gemini-3.1-flash-lite"
AYARLAR = Path(__file__).parent / ".streamlit" / "secrets.toml"
BEKLEME_SANIYESI = 3


def anahtari_oku():
    anahtar = os.environ.get("GEMINI_API_KEY")
    if not anahtar:
        try:
            with AYARLAR.open("rb") as dosya:
                anahtar = tomllib.load(dosya).get("GEMINI_API_KEY")
        except tomllib.TOMLDecodeError:
            raise RuntimeError("Sunucu anahtar ayarları okunamadı.") from None
    if not isinstance(anahtar, str) or not anahtar.strip():
        raise RuntimeError("Gemini bağlantısı yapılandırılmamış. Kayıtlı örneği inceleyebilirsin.")
    return anahtar.strip()


def geminiye_sor(prompt, sistem_promptu=None, sema=None):
    anahtar = anahtari_oku()

    istek = {"contents": [{"parts": [{"text": prompt}]}]}
    # Genel mülakat kurallarını adayın mesajından ayrı gönder.
    if sistem_promptu:
        istek["systemInstruction"] = {"parts": [{"text": sistem_promptu}]}
    # Yalnızca şema verilen deneylerde JSON yanıt iste.
    if sema is not None:
        istek["generationConfig"] = {
            "responseMimeType": "application/json",
            "responseJsonSchema": sema,
        }
    # Her çağrı için yalnızca 503 durumunda aynı isteği bir kez tekrarla.
    for deneme in range(2):
        try:
            durum, veri = _istek_gonder(istek, anahtar)
        except TimeoutError as hata:
            raise RuntimeError("Gemini isteği zaman aşımına uğradı. Lütfen tekrar deneyin.") from hata
        if durum == 200:
            return _metni_oku(veri)
        if durum == 429:
            raise RuntimeError("Gemini kullanım sınırına ulaşıldı (HTTP 429). Lütfen daha sonra deneyin.")
        if durum != 503:
            raise RuntimeError(f"Gemini isteği başarısız oldu (HTTP {durum}).")
        if deneme == 0:
            time.sleep(BEKLEME_SANIYESI)
    raise RuntimeError("Gemini iki denemede de hizmet veremedi (HTTP 503). Lütfen daha sonra deneyin.")


def _istek_gonder(istek, anahtar):
    baglanti = http.client.HTTPSConnection("generativelanguage.googleapis.com", timeout=45)
    try:
        baglanti.request(
            "POST", f"/v1beta/models/{MODEL}:generateContent",
            body=json.dumps(istek),
            headers={"Content-Type": "application/json", "x-goog-api-key": anahtar},
        )
        yanit = baglanti.getresponse()
        return yanit.status, json.loads(yanit.read()) if yanit.status == 200 else None
    finally:
        baglanti.close()


def _metni_oku(veri):
    adaylar = veri.get("candidates", [])
    if not adaylar or adaylar[0].get("finishReason") != "STOP":
        raise RuntimeError("Gemini tamamlanmış bir yanıt vermedi.")
    parcalar = adaylar[0]["content"]["parts"]
    metin = "".join(p.get("text", "") for p in parcalar if not p.get("thought"))
    if not metin.strip():
        raise RuntimeError("Gemini boş yanıt verdi.")
    return metin.strip()
