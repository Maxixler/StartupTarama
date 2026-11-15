#!/usr/bin/env python3
"""
test_radar_suite.py - Tüpraş Startup Radar Birim ve Güvenlik Test Paketi (Faz 4.4).

Gerçek `data/` klasörünü kirletmeden `tempfile.TemporaryDirectory` üzerinde çalışır.
Çalıştırma:
  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = KOK / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kesif  # noqa: E402
import osint_enrich  # noqa: E402
import radar  # noqa: E402
import web_app  # noqa: E402


class RadarSecurityAndCoreTests(unittest.TestCase):
    def test_ssrf_url_guard_blocks_internal_targets(self):
        for bad_url in (
            "http://127.0.0.1:8080/api/state",
            "http://localhost/admin",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/",
            "http://192.168.1.1/",
            "file:///C:/Windows/win.ini",
        ):
            ok, reason = web_app.guvenli_dis_url_mi(bad_url)
            self.assertFalse(ok, f"SSRF hedefi engellenmeliydi: {bad_url} ({reason})")

    def test_safe_redirect_handler_blocks_loopback_redirect(self):
        handler = web_app.SafeRedirectHandler()
        req = urllib.request.Request("https://example.com/start")
        with self.assertRaises(urllib.error.URLError):
            handler.redirect_request(
                req,
                None,
                302,
                "Found",
                {},
                "http://127.0.0.1:8080/api/state",
            )

    def test_osint_unsaved_mode_does_not_touch_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_osint = osint_enrich.OSINT_DIR
            orig_rapor = osint_enrich.RAPOR_OSINT
            try:
                osint_enrich.OSINT_DIR = tmp_path / "osint"
                osint_enrich.RAPOR_OSINT = tmp_path / "rapor_osint"
                res = osint_enrich.calistir_tek("https://example.com", "TempTestStartup", kaydet=False)
                self.assertIn("degerlendirme", res)
                self.assertFalse((tmp_path / "osint" / "tempteststartup.json").exists())
                self.assertFalse((tmp_path / "rapor_osint" / "tempteststartup_osint.md").exists())
            finally:
                osint_enrich.OSINT_DIR = orig_osint
                osint_enrich.RAPOR_OSINT = orig_rapor

    def test_db_kaydet_atomic_and_daily_backup_in_tempdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_db = radar.DB
            try:
                radar.DB = tmp_path / "radar.json"
                ilk_veri = {"guncelleme": "2026-01-01", "kayitlar": {"ilk": {"ad": "İlk", "skor": 70.0}}}
                radar.db_kaydet(ilk_veri)
                ikinci_veri = {"guncelleme": "2026-01-02", "kayitlar": {"test-co": {"ad": "Test Co", "skor": 78.0}}}
                radar.db_kaydet(ikinci_veri)
                self.assertTrue(radar.DB.exists())
                yuklenen = json.loads(radar.DB.read_text(encoding="utf-8"))
                self.assertIn("test-co", yuklenen["kayitlar"])
                yedekler = list((tmp_path / "yedek").glob("radar_*.json"))
                self.assertEqual(len(yedekler), 1)
            finally:
                radar.DB = orig_db

    def test_radar_scoring_and_constraints_validation(self):
        puanlar = {k: 4 for k in radar.AGIRLIKLAR}
        skor = radar.skor_hesapla(puanlar)
        self.assertEqual(skor, 80.0)
        self.assertEqual(radar.oneri_hesapla(skor, []), "Öncelikli")
        self.assertEqual(
            radar.oneri_hesapla(skor, [{"bayrak": "ATEX yok", "kritik": True}]),
            "Kısa liste",
        )

        ornek_kayit = {
            "ad": "UnitTest Botics",
            "web": "https://example.com",
            "ulke": "İsviçre",
            "alan": "robotik-drone",
            "ozet": "Rafineri saha muayene robotu.",
            "tupras_use_case": ["İzmit rafinerisi Zone 1 denetimi"],
            "saha": {"atex_iecex": "Var"},
            "mimari": {"deployment": "On-prem"},
            "puanlar": puanlar,
            "puan_gerekceleri": {k: "Test kanıtlı gerekçe" for k in radar.AGIRLIKLAR},
            "kirmizi_bayraklar": [
                {"bayrak": "Türkiye saha bakım partneri doğrulanmalı", "kritik": False},
                {"bayrak": "Gümrük ve batarya nakliye süresi", "kritik": False},
            ],
            "acik_sorular": [
                "ATEX Zone 1 sertifika numarası nedir?",
                "PoC bütçesi 10-30K EUR aralığında mı?",
            ],
            "kaynaklar": [
                {"url": "https://example.com", "baslik": "Resmi Site", "tier": 1, "tarih": "2026-01-01"},
                {"url": "https://rdap.org/domain/example.com", "baslik": "RDAP", "tier": 1, "tarih": "2026-01-01"},
            ],
            "guven": "Yüksek",
            "tarama_tarihi": "2026-01-01",
        }
        hatalar, _ = radar.dogrula(ornek_kayit)
        self.assertEqual(hatalar, [])

    def test_uzman_yorumu_uret_includes_go_badge_and_criteria_breakdown(self):
        puanlar = {k: 4 for k in radar.AGIRLIKLAR}
        puanlar["saha_uyumu"] = 5
        puanlar["tr_destek"] = 2
        kanitlar = {
            "alan": {"tur": "site", "etiket": "🔗 Siteden"},
            "atex_iecex": {"tur": "site", "etiket": "🔗 Siteden"},
            "ulke": {"tur": "osint", "etiket": "🛡️ OSINT"},
        }
        yorum = web_app.uzman_yorumu_uret(
            ad="TestStartup",
            alan="robotik-drone",
            skor=81.0,
            oneri="Öncelikli PoC",
            cvc_skor=82.0,
            cvc_karar="Doğrudan Yatırım Adayı",
            saha={"atex_iecex": "Var"},
            mimari={"deployment": "%100 on-prem"},
            fon={"toplam": "20M USD", "son_tur": "Series A"},
            puanlar=puanlar,
            alan_kanitlari=kanitlar,
        )
        self.assertIn("🟢 GO", yorum["karar_etiketi"])
        self.assertIn("Yüksek", yorum["kanit_guveni"])
        self.assertEqual(len(yorum["guclu_kriterler"]), 2)
        self.assertEqual(len(yorum["zayif_kriterler"]), 2)
        self.assertEqual(len(yorum["ilerleme_adimlari"]), 3)

    def test_kesif_kaynaklari_kaydet_rejects_ssrf_feeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_k = kesif.KAYNAK_JSON
            try:
                kesif.KAYNAK_JSON = Path(tmp) / "kaynaklar.json"
                with self.assertRaises(ValueError):
                    kesif.kaynaklari_kaydet(
                        {
                            "akislar": [
                                {"ad": "Local SSRF", "url": "http://127.0.0.1:8080/api/state"},
                            ],
                            "anahtar_kelimeler": ["atex", "ot security"],
                        },
                        url_kontrol_fn=web_app.guvenli_dis_url_mi,
                    )
            finally:
                kesif.KAYNAK_JSON = orig_k

    def test_baglam_gizlilik_kalkani_ve_ut_ges_algilama(self):
        # 1. UT ölçüm probu + iç terim maskeleme kontrolü
        ham_ut = "Tüpraş İzmit Rafinerisinde yüksek sıcaklık boru hatları için UT ölçüm probu araştırmam gerekiyor"
        analiz_ut = kesif.baglamdan_sorgu_uret(ham_ut)
        self.assertTrue(analiz_ut["gizlilik_kalkani_aktif"])
        self.assertGreaterEqual(len(analiz_ut["maskelenen_ic_terimler"]), 1)
        for q in analiz_ut["dis_sorgular"]:
            self.assertNotIn("tüpraş", q.lower())
            self.assertNotIn("tupras", q.lower())
            self.assertNotIn("izmit", q.lower())
        self.assertEqual(analiz_ut["kategori_kodu"], "ut_ndt_korozyon")

        adaylar_ut = kesif._katalogdan_eslestir(analiz_ut, ham_ut, radar)
        aday_adlari = [a["ad"] for a in adaylar_ut]
        self.assertIn("Ionix Advanced Technologies", aday_adlari)
        self.assertIn("Inductosense", aday_adlari)
        self.assertIn("Sensorlink", aday_adlari)

        # 2. GES (Güneş Enerji Santrali) bağlam kontrolü
        ham_ges = "Entek GES sahalarında termal drone ile güneş paneli hotspot ve anomali tespiti"
        analiz_ges = kesif.baglamdan_sorgu_uret(ham_ges)
        self.assertEqual(analiz_ges["kategori_kodu"], "ges_solar_yenilenebilir")
        self.assertIn("ATEX Muaf", analiz_ges["saha_ortami"])
        adaylar_ges = kesif._katalogdan_eslestir(analiz_ges, ham_ges, radar)
        ges_adlari = [a["ad"] for a in adaylar_ges]
        self.assertIn("Raptor Maps", ges_adlari)


if __name__ == "__main__":
    unittest.main()
