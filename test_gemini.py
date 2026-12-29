"""Gerçek anahtar ve ağ kullanmadan hata yönetimini dene."""
import unittest
import os
from unittest.mock import patch

from gemini import BEKLEME_SANIYESI, anahtari_oku, geminiye_sor


class GeminiTesti(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"GEMINI_API_KEY": ""}))
        self.enterContext(patch("gemini.AYARLAR"))
        self.enterContext(patch("gemini.tomllib.load", return_value={"GEMINI_API_KEY": "test"}))
        self.gonder = self.enterContext(patch("gemini._istek_gonder"))
        self.bekle = self.enterContext(patch("gemini.time.sleep"))

    def test_sunucu_anahtari_icin_dosya_gerekmez(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "ornek"}), patch("gemini.AYARLAR") as ayar:
            self.assertEqual(anahtari_oku(), "ornek")
            ayar.open.assert_not_called()

    def test_eksik_anahtarda_istek_yok(self):
        with patch("gemini.tomllib.load", return_value={}):
            with self.assertRaisesRegex(RuntimeError, "yapılandırılmamış"):
                geminiye_sor("Örnek")
        self.gonder.assert_not_called()

    def test_503_sonrasi_ayni_istek_basarili(self):
        veri = {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "Tamam"}]}}]}
        self.gonder.side_effect = [(503, None), (200, veri)]
        self.assertEqual(geminiye_sor("Örnek", "Rol"), "Tamam")
        self.bekle.assert_called_once_with(BEKLEME_SANIYESI)
        ilk, ikinci = self.gonder.call_args_list
        self.assertEqual(ilk, ikinci)

    def test_iki_503_sonrasi_dur(self):
        self.gonder.return_value = (503, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 503"):
            geminiye_sor("Örnek")
        self.bekle.assert_called_once_with(BEKLEME_SANIYESI)
        self.assertEqual(self.gonder.call_count, 2)

    def test_kota_ve_diger_hatalar_tekrarlanmaz(self):
        for kod in (429, 403, 400):
            self.gonder.reset_mock()
            self.gonder.return_value = (kod, None)
            with self.assertRaisesRegex(RuntimeError, f"HTTP {kod}"):
                geminiye_sor("Örnek")
            self.gonder.assert_called_once()
            self.bekle.assert_not_called()

    def test_zaman_asimi_tekrarlanmaz(self):
        self.gonder.side_effect = TimeoutError()
        with self.assertRaisesRegex(RuntimeError, "zaman aşımına"):
            geminiye_sor("Örnek")
        self.gonder.assert_called_once()
        self.bekle.assert_not_called()
