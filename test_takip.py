"""Kota kullanmadan takip kararını ve soruların birbirinden bağımsızlığını denetle."""
import json
import unittest
from unittest.mock import patch

from mulakat import turu_puanla


ILK = {"pozisyon": "Python Developer", "seviye": "Junior",
       "soru": "İlk senaryo", "olcutler": ["A", "B", "C", "D"]}
TAKIP = {"soru": "İkinci senaryo", "olcutler": ["E", "F", "G", "H"]}


def yanit(puan, **ek):
    return json.dumps({"toplam_puan": puan, "olcutler": [
        {"puan": int(i < puan), "gerekce": "Test"} for i in range(4)
    ], **ek})


@patch("mulakat.geminiye_sor")
class TakipTesti(unittest.TestCase):
    def test_tam_puanda_takip_yok(self, api):
        for metin in (yanit(4), yanit(4, takip=TAKIP)):
            api.return_value = metin
            sonuc, yeni = turu_puanla(ILK, "Tam")
            self.assertIsNone(yeni)
            self.assertNotIn("takip", sonuc)

    def test_eksik_puanda_olcutler_cevaptan_once_belirlenir(self, api):
        for puan in range(4):
            api.return_value = yanit(puan, takip=TAKIP)
            sonuc, yeni = turu_puanla(ILK, "Eksik")
            self.assertEqual(sonuc["toplam_puan"], puan)
            self.assertEqual(yeni, {**ILK, **TAKIP})
            self.assertNotIn("takip", sonuc)
        self.assertEqual(api.call_count, 4)

    def test_ikinci_istekte_yalnizca_takip_verisi_var(self, api):
        api.side_effect = [yanit(2, takip=TAKIP), yanit(1)]
        ilk, soru = turu_puanla(ILK, "Önceki cevap")
        ikinci, yeni = turu_puanla(soru, "Yeni cevap", takip=True)
        metin = api.call_args.args[0]
        self.assertEqual(json.loads(metin[metin.index("{"):]),
                         {**ILK, **TAKIP, "aday_cevabi": "Yeni cevap"})
        self.assertEqual((ilk["toplam_puan"], ikinci["toplam_puan"]), (2, 1))
        self.assertNotIn("takip", api.call_args.kwargs["sema"]["properties"])
        self.assertIsNone(yeni)

    def test_hatali_takip_reddedilir(self, api):
        for soru in (None, {**TAKIP, "olcutler": ["a"] * 4},
                     {**TAKIP, "soru": ILK["soru"]}, {**TAKIP, "olcutler": ILK["olcutler"]}):
            api.return_value = yanit(2, takip=soru)
            with self.assertRaises(ValueError):
                turu_puanla(ILK, "Eksik")

    def test_tutarsiz_puanlar_kaydedilmez(self, api):
        for hata in ("toplam", "puan", "gerekce", "adet"):
            veri = json.loads(yanit(4))
            if hata == "toplam":
                veri["toplam_puan"] = 3
            elif hata == "puan":
                veri["olcutler"][0]["puan"] = True
            elif hata == "gerekce":
                veri["olcutler"][0]["gerekce"] = " "
            else:
                veri["olcutler"].pop()
            api.return_value = json.dumps(veri)
            with self.assertRaises(ValueError):
                turu_puanla(ILK, "Cevap")
