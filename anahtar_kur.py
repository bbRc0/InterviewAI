"""Yerel kurulum. Anahtarı ekrana veya günlüklere yazmaz."""
import http.client
import json
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import ttk

HEDEF = Path(__file__).parent / ".streamlit" / "secrets.toml"
MODEL = "gemini-3.1-flash-lite"
PROMPT = "Yalnızca şu iki kelimeyle yanıt ver: Bağlantı başarılı"


def baglantiyi_dene(anahtar):
    # Anahtar yalnızca Google'ın Gemini API adresine HTTP üstbilgisinde gider.
    baglanti = http.client.HTTPSConnection("generativelanguage.googleapis.com", timeout=18)
    try:
        istek = {"contents": [{"parts": [{"text": PROMPT}]}]}
        baglanti.request("POST", f"/v1beta/models/{MODEL}:generateContent",
                        body=json.dumps(istek),
                        headers={"Content-Type": "application/json", "x-goog-api-key": anahtar})
        yanit = baglanti.getresponse()
        if yanit.status != 200:
            return yanit.status
        veri = json.loads(yanit.read())
        return 200 if veri.get("candidates") else 0
    finally:
        baglanti.close()


def kaydet(anahtar, hedef=HEDEF):
    hedef.parent.mkdir(exist_ok=True)
    # Mevcut ayar dosyasını yanlışlıkla değiştirme.
    with hedef.open("x", encoding="utf-8") as dosya:
        dosya.write("GEMINI_API_KEY = " + json.dumps(anahtar) + "\n")


def arayuz():
    pencere = tk.Tk()
    pencere.title("InterviewAI | Gemini kurulumu")
    pencere.resizable(False, False)
    pencere.option_add("*Font", "{Segoe UI} 11")
    alan = ttk.Frame(pencere, padding=22)
    alan.pack()
    def yazi(metin):
        ttk.Label(alan, text=metin, wraplength=495).pack(anchor="w", pady=5)
    ttk.Label(alan, text="InterviewAI için Gemini bağlantısı",
              font=("Segoe UI", 16, "bold")).pack(anchor="w")
    yazi("1. Google AI Studio’da ücretsiz projeni seç. Anahtar varsa kopyala. Yoksa Create API key ile oluştur. Ücretli plan açma.")
    ttk.Button(alan, text="Google AI Studio’yu aç",
               command=lambda: webbrowser.open("https://aistudio.google.com/apikey")).pack(anchor="w", pady=6)
    yazi("2. API anahtarını aşağıya yapıştır. Anahtarı sohbete gönderme.")
    girdi = ttk.Entry(alan, show="*", width=55, exportselection=False)
    girdi.pack(fill="x", pady=4)
    yazi("3. Düğme, Gemini 3.1 Flash-Lite’a bir deneme isteği gönderir. Başarılı olursa anahtar bu bilgisayarda .streamlit/secrets.toml dosyasına düz metin olarak kaydedilir. Dosya Git tarafından yok sayılır.")
    durum = tk.StringVar()
    def dene():
        if HEDEF.exists():
            durum.set("Ayar dosyası zaten var. Mevcut dosya değiştirilmedi.")
            return
        anahtar = girdi.get().strip()
        if len(anahtar) < 15 or not anahtar.isascii() or not anahtar.isprintable() or " " in anahtar:
            durum.set("Sadece anahtar değerini kopyalayıp yapıştır.")
            return
        dugme.config(state="disabled")
        durum.set("Google Gemini bağlantısı deneniyor…")
        pencere.update_idletasks()
        try:
            kod = baglantiyi_dene(anahtar)
        except (OSError, ValueError, http.client.HTTPException):
            kod = None
        if kod == 200:
            try:
                kaydet(anahtar)
            except OSError:
                durum.set("Bağlantı başarılı, ancak dosya kaydedilemedi. Klasör izinlerini kontrol et.")
                return
            girdi.delete(0, "end")
            durum.set("Bağlantı başarılı. Anahtar kaydedildi. Pencereyi kapatabilirsin.")
            return
        dugme.config(state="normal")
        if kod is None:
            durum.set("Bağlantı kurulamadı. İnternet bağlantını kontrol et.")
        elif kod in (400, 401, 403):
            durum.set(f"HTTP {kod}. Anahtarı ve proje erişimini kontrol et. Yeni anahtar için bir dakika bekleyip tekrar dene.")
        elif kod == 429:
            durum.set("HTTP 429. Ücretsiz kotayı kontrol et. Ücretli plan açmana gerek yok.")
        else:
            durum.set(f"Test tamamlanamadı (kod {kod}). Sohbette yalnızca bu kodu paylaş.")
    dugme = ttk.Button(alan, text="Bağlantıyı dene ve kaydet", command=dene)
    dugme.pack(anchor="w", pady=6)
    ttk.Label(alan, textvariable=durum, wraplength=490, foreground="#145b88").pack(anchor="w", pady=4)
    girdi.focus_set()
    pencere.mainloop()


if __name__ == "__main__":
    arayuz()
