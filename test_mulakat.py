"""API kotası kullanmadan seçimleri ve üç istek arasındaki veri aktarımını test et."""
import json
import unittest
from unittest.mock import patch

from mulakat import POZISYONLAR, SEVIYELER, soru_uret, degerlendir


class MulakatTesti(unittest.TestCase):
    @patch("mulakat.geminiye_sor")
    def test_tum_secimler(self, api):
        self.assertEqual((len(POZISYONLAR), len(SEVIYELER)), (6, 3))
        for pozisyon, alan in POZISYONLAR.items():
            for seviye, zorluk in SEVIYELER.items():
                with self.subTest(pozisyon=pozisyon, seviye=seviye):
                    soru = {"soru": f"{seviye} {pozisyon} 1) A 2) B 3) C 4) D", "olcutler": ["a", "b", "c", "d"]}
                    kontrol = {"karar": "duzelt", "gerekce": "Bir girdi eksikti.",
                               "soru": "1) E 2) B 3) C 4) D", "olcutler": ["e", "b", "c", "d"]}
                    sonuc = {
                        "olcutler": [{"puan": i, "gerekce": "Test"} for i in (1, 1, 1, 0)],
                        "toplam_puan": 3, "takip_sorusu": "Bir örnek verir misin?",
                    }
                    api.reset_mock()
                    api.side_effect = [json.dumps(soru), json.dumps(kontrol), json.dumps(sonuc)]
                    tur = soru_uret(pozisyon, seviye)
                    uretim, inceleme = api.call_args_list
                    for metin in (pozisyon, alan, seviye, zorluk):
                        self.assertIn(metin, uretim.kwargs["prompt"])
                    self.assertEqual(uretim.kwargs["sistem_promptu"].count("Uygun ölçütler"), 2)
                    self.assertEqual(json.loads(inceleme.kwargs["prompt"]),
                                     {**soru, "pozisyon": pozisyon, "seviye": seviye})
                    self.assertEqual(tur, {"pozisyon": pozisyon, "seviye": seviye,
                                           "soru": kontrol["soru"], "olcutler": kontrol["olcutler"]})
                    cevap = 'Örnek "cevap"'
                    self.assertEqual(degerlendir(tur, cevap), sonuc)
                    self.assertEqual(api.call_count, 3)
                    self.assertNotIn("Uygun ölçütler", api.call_args.kwargs["sistem_promptu"])
                    son_mesaj = api.call_args.args[0]
                    kayit = json.loads(son_mesaj[son_mesaj.index("{"):])
                    self.assertEqual(kayit, {**tur, "aday_cevabi": cevap})

    @patch("mulakat.geminiye_sor")
    def test_onay_ve_red(self, api):
        soru = {"soru": "1) A 2) B 3) C 4) D", "olcutler": ["a", "b", "c", "d"]}
        onay = {"karar": "onayla", "gerekce": "Dört madde uyumlu.", "soru": "", "olcutler": []}
        api.side_effect = [json.dumps(soru), json.dumps(onay)]
        self.assertEqual(soru_uret("Python Developer", "Junior"),
                         {**soru, "pozisyon": "Python Developer", "seviye": "Junior"})
        for ek in (soru, {"soru": "Başka", "olcutler": ["x", "y", "z", "w"]}):
            api.reset_mock()
            api.side_effect = [json.dumps(soru), json.dumps({**onay, **ek})]
            self.assertEqual(soru_uret("Python Developer", "Junior"),
                             {**soru, "pozisyon": "Python Developer", "seviye": "Junior"})
            self.assertEqual(api.call_count, 2)
        for hata in ({"karar": "reddet"}, {"karar": "belirsiz"},
                     {"karar": "duzelt", "soru": "Eksik", "olcutler": soru["olcutler"]},
                     {"karar": "duzelt", "soru": soru["soru"], "olcutler": ["a"] * 4}):
            api.reset_mock()
            api.side_effect = [json.dumps(soru), json.dumps({**onay, **hata})] * 2
            with self.assertRaisesRegex(ValueError, "Uygun bir mülakat sorusu oluşturulamadı"):
                soru_uret("Python Developer", "Junior")
            self.assertEqual(api.call_count, 4)

    @patch("mulakat.geminiye_sor")
    def test_yeni_soruyu_kontrol_edip_puanla(self, api):
        ilk = {"soru": "1) A 2) B 3) C 4) D", "olcutler": ["a", "b", "c", "d"]}
        yeni = {"soru": "1) E 2) F 3) G 4) H", "olcutler": ["e", "f", "g", "h"]}
        onay = {"karar": "onayla", "gerekce": "Uygun.", "soru": "", "olcutler": []}
        sonuc = {"olcutler": [{"puan": 1, "gerekce": "Doğru."}] * 4,
                 "toplam_puan": 4, "takip_sorusu": "Nasıl test edersin?"}
        for hata in ({"karar": "reddet"}, {"karar": "duzelt", "olcutler": []}):
            api.reset_mock()
            api.side_effect = list(map(json.dumps, [ilk, {**onay, **hata}, yeni, onay, sonuc]))
            tur = soru_uret("Python Developer", "Junior")
            self.assertEqual(tur, {**yeni, "pozisyon": "Python Developer", "seviye": "Junior"})
            self.assertIn(ilk["soru"], api.call_args_list[2].kwargs["prompt"])
            self.assertEqual(json.loads(api.call_args_list[3].kwargs["prompt"]), tur)
            self.assertEqual(degerlendir(tur, "Cevabım"), sonuc)
            self.assertEqual(api.call_count, 5)
            mesaj = api.call_args.args[0]
            self.assertEqual(json.loads(mesaj[mesaj.index("{"):]), {**tur, "aday_cevabi": "Cevabım"})

    @patch("mulakat.geminiye_sor")
    def test_ayni_soru_tekrar_gosterilmez(self, api):
        soru = {"soru": "1) A 2) B 3) C 4) D", "olcutler": ["a", "b", "c", "d"]}
        ret = {"karar": "reddet", "gerekce": "Hatalı.", "soru": "", "olcutler": []}
        api.side_effect = list(map(json.dumps, [soru, ret, soru, {**ret, "karar": "onayla"}]))
        with self.assertRaisesRegex(ValueError, "Uygun bir mülakat sorusu oluşturulamadı"):
            soru_uret("Python Developer", "Junior")
        self.assertEqual(api.call_count, 4)

    @patch("mulakat.geminiye_sor")
    def test_servis_hatasi_taslagi_gostermez(self, api):
        soru = {"soru": "1) A 2) B 3) C 4) D", "olcutler": ["a", "b", "c", "d"]}
        api.side_effect = [json.dumps(soru), RuntimeError("HTTP 503")]
        with self.assertRaises(RuntimeError):
            soru_uret("Python Developer", "Junior")

    @patch("mulakat.geminiye_sor")
    def test_gecersiz_girdi_kota_harcamaz(self, api):
        with self.assertRaises(ValueError):
            soru_uret("Python Developer", "Bilinmeyen")
        with self.assertRaises(ValueError):
            degerlendir({}, "  ")
        api.assert_not_called()

    @patch("mulakat.geminiye_sor")
    def test_hatali_olcutleri_reddet(self, api):
        for liste in (["a", "b"], ["a", "b", "c", "a"], ["a", "b", "c", " "]):
            api.reset_mock()
            api.return_value = json.dumps({"soru": "Soru?", "olcutler": liste})
            with self.assertRaises(ValueError):
                soru_uret("Python Developer", "Junior")
            self.assertEqual(api.call_count, 2)


if __name__ == "__main__":
    unittest.main()
