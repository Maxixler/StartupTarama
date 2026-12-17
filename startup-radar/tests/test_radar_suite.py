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

import atlas_intel  # noqa: E402
import fincept_intel  # noqa: E402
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

    def test_atlas_import_profile_filtering_and_standalone_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_json = atlas_intel.ATLAS_DATA_JSON
            try:
                atlas_intel.ATLAS_DATA_JSON = Path(tmp) / "atlas_data.json"
                imported = atlas_intel.import_from_atls_html()
                self.assertEqual(len(imported["themes"]), 5)
                self.assertEqual(len(imported["benchmarks"]), 6)
                self.assertEqual(len(imported["regulations"]), 8)
                self.assertGreaterEqual(len(imported["news"]), 696)
                self.assertEqual(len(imported["companies"]), 165)
                self.assertEqual(len(imported["rounds"]), 196)

                team_view = atlas_intel.get_atlas_view("team")
                pub_view = atlas_intel.get_atlas_view("public")
                self.assertTrue(team_view["profile"]["licensed"])
                self.assertFalse(pub_view["profile"]["licensed"])
                self.assertEqual(len(team_view["companies"]), 165)
                self.assertEqual(len(pub_view["companies"]), 22)
                self.assertEqual(len(pub_view["rounds"]), 25)
                self.assertTrue(all(not c.get("licensed") for c in pub_view["companies"]))
                self.assertTrue(all(not r.get("licensed") for r in pub_view["rounds"]))

                pub_html = atlas_intel.export_standalone_html("public")
                self.assertIn("default-src 'none'", pub_html)
                self.assertIn('"licensed": false', pub_html)
                # 'Antora' has url=None and licensed=True in team data; must NOT leak into public export
                self.assertNotIn('"company": "Antora"', pub_html)
            finally:
                atlas_intel.ATLAS_DATA_JSON = orig_json

    def test_atlas_signal_and_theme_classifier(self):
        self.assertEqual(atlas_intel.classify_theme("Green hydrogen PEM electrolyzer raises $25M Series A"), "hydrogen")
        self.assertEqual(atlas_intel.classify_theme("Direct air capture CO2 mineralization CCUS plant opens"), "ccus")
        self.assertEqual(atlas_intel.classify_theme("Sustainable aviation fuel AtJ SAF refinery offtake deal"), "low_carbon_fuels")
        self.assertEqual(atlas_intel.classify_theme("Thermal energy storage heat battery for industrial steam"), "storage_heat")
        self.assertEqual(atlas_intel.classify_theme("Membrane separation reduces industrial distillation energy"), "industrial_efficiency")

        self.assertEqual(atlas_intel.classify_signal_type("Startup raises $18M in Series B funding"), "funding")
        self.assertEqual(atlas_intel.classify_signal_type("EU CBAM regulation phased in with new threshold"), "regulatory_signal")
        self.assertEqual(atlas_intel.classify_signal_type("New pilot demonstration unit at refinery"), "pilot")
        self.assertEqual(atlas_intel.classify_signal_type("Academic study on catalysis", is_academic=True), "publication")

    def test_kesif_decarbonization_context_and_atlas_catalog_match(self):
        ham = "Tüpraş için yeşil hidrojen elektrolizör ve karbon yakalama teknolojisi"
        analiz = kesif.baglamdan_sorgu_uret(ham)
        self.assertGreaterEqual(len(analiz["maskelenen_ic_terimler"]), 1)
        for q in analiz["dis_sorgular"]:
            self.assertNotIn("tüpraş", q.lower())
            self.assertNotIn("tupras", q.lower())
        self.assertIn(analiz["kategori_kodu"], ("hidrojen_elektroliz", "ccus_karbon_yakalama"))

        adaylar = kesif._katalogdan_eslestir(analiz, ham, radar)
        adlar = [a["ad"] for a in adaylar]
        self.assertTrue(any(x in adlar for x in ("H2SITE", "Stargate Hydrogen", "NewHydrogen")))

    def test_atlas_pubdate_clamps_future_and_noise_filter(self):
        import datetime as dt

        today_s = dt.date.today().isoformat()
        self.assertLessEqual(atlas_intel._parse_pubdate("2027-09-30"), today_s)
        self.assertLessEqual(atlas_intel._parse_pubdate("2099-01-01"), today_s)
        self.assertEqual(atlas_intel._parse_pubdate("2026-11-10"), min("2026-11-10", today_s))

        self.assertIsNotNone(atlas_intel._NOISE_EXCLUDE_RE.search("Hyundai IONIQ 3 named European Car of the Year"))
        self.assertIsNotNone(atlas_intel._NOISE_EXCLUDE_RE.search("New BYD Dolphin electric car SUV review"))
        self.assertIsNone(atlas_intel._NOISE_EXCLUDE_RE.search("Green hydrogen PEM electrolyzer raises $30M Series B"))
        self.assertEqual(atlas_intel.classify_theme("Grid-scale BESS 200 MWh storage project reaches financial close"), "storage_heat")
        self.assertEqual(atlas_intel.classify_theme("Refinery post-combustion flue gas amine CCUS capture unit"), "ccus")

    def test_web_app_radar_csv_uret_selected_slugs(self):
        db = radar.db_yukle().get("kayitlar", {})
        self.assertGreaterEqual(len(db), 2)
        all_csv = web_app.radar_csv_uret(db)
        self.assertTrue(all_csv.startswith(b"\xef\xbb\xbf"))
        sel_csv = web_app.radar_csv_uret(db, ["distran", "claroty"])
        lines = [ln for ln in sel_csv.decode("utf-8-sig").splitlines() if ln.strip()]
        self.assertEqual(len(lines), 3)
        self.assertIn("Distran", lines[1] + lines[2])
        self.assertIn("Claroty", lines[1] + lines[2])

    def test_expanded_open_innovation_catalog_and_all_10_radar_areas(self):
        # Katalog 120+ girişim ve 10 resmi Açık İnovasyon alanının tamamını kapsamalı
        self.assertGreaterEqual(len(kesif.ENDUSTRIYEL_STARTUP_KATALOGU), 120)
        self.assertGreaterEqual(len(kesif.BAGLAM_KURAL_SETI), 18)
        katalog_alanlar = {k["alan"] for k in kesif.ENDUSTRIYEL_STARTUP_KATALOGU}
        self.assertEqual(katalog_alanlar, set(radar.ALANLAR))

        # Radar.json içinde de 10/10 resmi Açık İnovasyon alanı temsil edilmeli
        radar_kayitlar = radar.db_yukle().get("kayitlar", {})
        self.assertGreaterEqual(len(radar_kayitlar), 25)
        radar_alanlar = {v["alan"] for v in radar_kayitlar.values()}
        self.assertEqual(radar_alanlar, set(radar.ALANLAR))

        # Yeni Açık İnovasyon bağlam kümeleri (P&ID/3B İkiz, Dijital LOTO, Bakım RAG, MCC ESA) doğru eşleşmeli
        for metin, beklenen_kat, beklenen_sirket in [
            ("Tüpraş rafinerisinde 3B lazer tarama nokta bulutu ve eski P&ID şemalarını sayısallaştırma", "dijital_ikiz_3d_pid", "Samp"),
            ("İş izni süreçlerinde pilsiz akıllı kilit ve dijital LOTO saha donanımı", "gomulu_edge_loto_ex", "iLOQ"),
            ("Bakım teknisyeni için OEM el kitabı RAG yardımcı pilotu ve on-prem LLM prompt injection güvenliği", "kurumsal_bakim_bilgi_ai", "Knowron"),
            ("MCC elektrik panosu içinden motor akım imzası ESA ile pompa kavitasyon kestirimci bakımı", "kestirimci_bakim_ai_ikiz", "Samotics"),
        ]:
            an = kesif.baglamdan_sorgu_uret(metin)
            self.assertEqual(an["kategori_kodu"], beklenen_kat)
            for q in an["dis_sorgular"]:
                self.assertNotIn("tüpraş", q.lower())
            eslesen = kesif._katalogdan_eslestir(an, metin, radar)
            self.assertIn(beklenen_sirket, [x["ad"] for x in eslesen])
            ilk = next(x for x in eslesen if x["ad"] == beklenen_sirket)
            self.assertTrue(ilk.get("asama"))
            self.assertTrue(ilk.get("mimari"))
            self.assertTrue(ilk.get("alt_alan"))

    def test_enriched_atlas_11_themes_open_innovation_and_metadata_completeness(self):
        # Açık İnovasyon tema sınıflandırıcı kontrolü
        self.assertEqual(atlas_intel.classify_theme("ANYbotics ANYmal X ATEX inspection robot deployment"), "robotics_drones")
        self.assertEqual(atlas_intel.classify_theme("Ultrasonic thickness corrosion under insulation PAUT probe"), "ndt_integrity")
        self.assertEqual(atlas_intel.classify_theme("Industrial IoT WirelessHART valve position sensor and digital LOTO"), "iiot_edge_loto")
        self.assertEqual(atlas_intel.classify_theme("OT cybersecurity passive ICS network monitoring IEC 62443 NIS2"), "ot_cyber")
        self.assertEqual(atlas_intel.classify_theme("Predictive maintenance electrical signature analysis and maintenance copilot"), "industrial_ai_rag")
        self.assertEqual(atlas_intel.classify_theme("Optical gas imaging workplace safety PPE computer vision 3D point cloud P&ID"), "vision_digital_twin")

        # Zenginleştirilmiş atlas_data.json bütünlük ve sızıntısızlık kontrolü
        team_v = atlas_intel.get_atlas_view("team")
        pub_v = atlas_intel.get_atlas_view("public")
        self.assertEqual(len(team_v["themes"]), 11)
        pillars = {t.get("pillar") for t in team_v["themes"]}
        self.assertEqual(pillars, {"inovasyon", "dekarbonizasyon"})
        self.assertGreaterEqual(len(team_v["companies"]), 280)
        self.assertGreaterEqual(len(pub_v["companies"]), 140)
        self.assertGreaterEqual(len(team_v["benchmarks"]), 9)
        self.assertGreaterEqual(len(team_v["regulations"]), 14)

        # Tüm şirketlerde ülke, aşama, açıklama, tema ve pillar dolu olmalı; public görünümde licensed sızmamalı
        self.assertTrue(all(c.get("country") and c.get("stage") and c.get("description") and c.get("theme") and c.get("pillar") for c in team_v["companies"]))
        self.assertTrue(all(c.get("public") is not False and not c.get("licensed") for c in pub_v["companies"]))
        self.assertTrue(all(not r.get("licensed") for r in pub_v["rounds"]))

    def test_dual_lens_ventures_portfolio_matching_and_ic_opinion(self):
        # 1) Tüpraş Ventures portföy çakışma & sinerji motoru
        ovl_robot = fincept_intel.ventures_portfoy_eslestir(
            "robotik-drone",
            "Unitree Industrial",
            "Quadruped autonomous inspection robot crawler for visual inspection",
        )
        self.assertTrue(any(x["portfoy_sirket"] == "AISField" and "Çakışma" in x["iliski_tipi"] for x in ovl_robot))
        self.assertTrue(any("Emerald" in x["portfoy_sirket"] for x in ovl_robot))

        ovl_h2 = fincept_intel.ventures_portfoy_eslestir(
            "enerji-dekarb",
            "ElectrolyzerX",
            "Green hydrogen PEM electrolyzer stack for industrial decarbonization",
        )
        self.assertTrue(any(x["portfoy_sirket"] == "Verdagy" for x in ovl_h2))

        # 2) CVC manuel güncelleme ve gerekçe saklama
        base_tv = fincept_intel.tupras_ventures_cvc_hesapla(
            {
                "ad": "DemoStartup",
                "alan": "robotik-drone",
                "saha": {"atex_iecex": "Var"},
                "puanlar": {c: 4 for c in radar.AGIRLIKLAR},
                "fon": {"toplam": "$15M", "son_tur": "Series A", "yatirimcilar": ["Emerald"]},
                "fiyat_bilgisi": "RaaS",
                "referanslar": [],
            },
            {"tier_a": [], "tier_b": ["Emerald"], "tier_c": [], "stratejik_ref": []},
        )
        self.assertIn("portfoy_eslesme", base_tv)
        updated_tv = web_app.cvc_manuel_hesapla(
            base_tv,
            {"asama_degerleme_uyumu": 5, "stratejik_sinerji": 5},
            {"asama_degerleme_uyumu": "Series A 25M pre-money ideal bilet"},
        )
        self.assertGreaterEqual(updated_tv["cvc_skor"], 80.0)
        self.assertEqual(
            updated_tv["kriter_gerekceleri"]["asama_degerleme_uyumu"],
            "Series A 25M pre-money ideal bilet",
        )

        # 3) Ventures IC uzman görüşü: erken aşama GO vs geç aşama SADECE POC
        vy_go = web_app.ventures_uzman_yorumu_uret(
            ad="DemoStartup",
            alan="robotik-drone",
            tv_cvc=updated_tv,
            cvc_sinif={"tier_a": [], "tier_b": ["Emerald"], "tier_c": []},
            portfoy_eslesme=ovl_robot,
            fon={"toplam": "$15M", "son_tur": "Series A"},
            ventures_notlari={"degerleme_bilet": "$25M pre / $1.5M ticket"},
        )
        self.assertEqual(vy_go["karar_etiketi"], "IC GÜNDEMİ (GO)")
        self.assertEqual(len(vy_go["ilerleme_adimlari"]), 3)

        late_tv = web_app.cvc_manuel_hesapla(base_tv, {"asama_degerleme_uyumu": 1})
        vy_late = web_app.ventures_uzman_yorumu_uret(
            ad="UnicornCorp",
            alan="ot-siber",
            tv_cvc=late_tv,
            cvc_sinif={"tier_a": [], "tier_b": [], "tier_c": ["Sequoia"]},
            portfoy_eslesme=[],
            fon={"toplam": "$600M", "son_tur": "Series F"},
        )
        self.assertEqual(vy_late["karar_etiketi"], "SADECE POC / GEÇ AŞAMA")

    def test_otomatik_scout_analizi_ventures_lens_offline_mock(self):
        orig_sayfa_cek = web_app.sayfa_cek
        orig_osint = web_app.osint_enrich.calistir_tek
        try:
            web_app.sayfa_cek = lambda url, timeout=6: {
                "url": url,
                "status": 200,
                "ok": True,
                "title": "H2Membrane Tech",
                "description": "ETH Zurich spin-off building patented green hydrogen electrolyzer membranes.",
                "text": "Series A $12M backed by Emerald and Shell Ventures. Patented membrane technology with enterprise annual subscription and ARR growth.",
                "links": [],
            }
            web_app.osint_enrich.calistir_tek = lambda url, ad, kayit=None, kaydet=False: {
                "ad": ad,
                "domain": "h2membrane.example",
                "degerlendirme": {"skor": 82, "seviye": "Güçlü", "bulgular": ["Valid TLS"], "riskler": []},
                "dns": {"ips": ["1.2.3.4"]},
                "ssl": {"valid": True, "issuer_org": "Let's Encrypt"},
                "rdap": {"registration_date": "2021-03-10"},
                "tech": {"cloud_signals": []},
            }
            res = web_app.otomatik_scout_analizi("https://h2membrane.example", "H2Membrane", lens="ventures")
            self.assertEqual(res["lens"], "ventures")
            va = res["ventures_analiz"]
            self.assertGreaterEqual(va["toplam_sinyal"], 3)
            self.assertTrue(va["sinyaller"]["fonlama_tur"])
            self.assertTrue(va["sinyaller"]["sendikasyon_cvc"])
            self.assertIn("tupras_ventures", va)
            self.assertIn("portfoy_eslesme", va)
            self.assertTrue(va["uzman_yorumu"]["karar_etiketi"])
            # Dış DD linklerinde hiçbir kurum içi gizli ifade olmamalı (CONSTRAINTS.md)
            for lnk in va["dis_arastirma_linkleri"]:
                u_low = lnk["url"].lower()
                for yasak in ("tupras", "tüpraş", "koc", "koç", "entek", "izmit", "aliağa"):
                    self.assertNotIn(yasak, u_low)
        finally:
            web_app.sayfa_cek = orig_sayfa_cek
            web_app.osint_enrich.calistir_tek = orig_osint


if __name__ == "__main__":
    unittest.main()
