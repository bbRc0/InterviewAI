"""InterviewAI web arayüzü. Her tarayıcı oturumunun mülakatı ayrıdır."""
import json
from pathlib import Path

import streamlit as st

from mulakat import POZISYONLAR, SEVIYELER, turu_puanla, soru_uret

KLASOR = Path(__file__).parent
st.set_page_config(page_title="InterviewAI · Teknik mülakat provası", page_icon="💬", layout="wide")


def oku(dosya):
    return (KLASOR / dosya).read_text(encoding="utf-8")


def ornek_sonuc():
    # İki gerçek puanlama da kayıtlı. Demo açılırken API çağrısı yapılmaz.
    return json.loads(oku("test_sonuclari/18_ayri_puan.json"))


def islem_yap():
    """Tarayıcı yalnızca seçimi veya cevabı gönderir. Ölçütler sunucuda kalır."""
    durum = st.session_state
    olay = durum.panel.olay
    durum.hata = ""
    durum.surum += 1
    try:
        if olay["tip"] == "basla":
            durum.tur = soru_uret(olay["pozisyon"], olay["seviye"])
            durum.ekran = "soru"
        elif olay["tip"] in ("cevap", "takip"):
            cevap = olay["metin"].strip()
            if not cevap or len(cevap) > 5000:
                raise ValueError("Cevabın 1 ile 5000 karakter arasında olmalı.")
            tur = durum.tur
            takip = olay["tip"] == "takip"
            if tur is None or durum.ekran != ("sonuc" if takip else "soru"):
                raise ValueError("Bu soru artık yanıt beklemiyor.")
            sonuc, yeni = turu_puanla(tur, cevap, takip=takip)
            kayit = {**tur, "cevap": cevap, "sonuc": sonuc}
            if takip:
                durum.gecmis[0]["takip"] = kayit
            else:
                kayit["takip_sorusu"] = yeni["soru"] if yeni else ""
                durum.gecmis.insert(0, kayit)
                durum.gecmis = durum.gecmis[:10]
            # Yeni ölçütler yalnızca sunucuda, takip cevabı gelene kadar saklanır.
            durum.tur = yeni
            durum.ekran = "sonuc"
        elif olay["tip"] == "temizle":
            durum.gecmis = []
            durum.tur = None
            durum.ekran = "gecmis"
        elif olay["tip"] == "bitir":
            durum.tur = None
            durum.ekran = "ana"
    except (RuntimeError, ValueError) as hata:
        durum.hata = str(hata)
    except FileNotFoundError:
        durum.hata = "Sunucu yapılandırması eksik. Kayıtlı örneği inceleyebilirsin."
    except OSError:
        durum.hata = "Gemini ile bağlantı kurulamadı. Bağlantını kontrol edip tekrar dene."


durum = st.session_state
for ad, deger in {"surum": 0, "ekran": "ana", "gecmis": [], "hata": "", "tur": None}.items():
    durum.setdefault(ad, deger)

# Standart Streamlit araç çubuğunun yerine kendi menümüzü kullanıyoruz.
st.html("""<style>
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stStatusWidget"] {display:none}
[data-testid="stMainBlockContainer"] {max-width:none;padding:0}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {gap:0}
[data-stale="true"] {opacity:1 !important}
</style>""")

panel = st.components.v2.component(
    "interviewai",
    html='<div id="interview"></div>',
    css=oku("web/stil.css"),
    js=oku("web/grafik.js") + "\n" + oku("web/arayuz.js"),
)

panel(
    key="panel",
    data={
        "roller": list(POZISYONLAR), "seviyeler": list(SEVIYELER),
        "ekran": durum.ekran, "surum": durum.surum, "hata": durum.hata,
        "soru": durum.tur["soru"] if durum.tur else "",
        "secim": [durum.tur["pozisyon"], durum.tur["seviye"]] if durum.tur else [],
        "gecmis": durum.gecmis, "ornek": ornek_sonuc(),
    },
    on_olay_change=islem_yap,
)
