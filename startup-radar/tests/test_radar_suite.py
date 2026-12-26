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
import kaynak_kalitesi  # noqa: E402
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

    def test_kaynak_kalitesi_blocks_junk_publishers_and_normalizes_tier1(self):
        for bad_pub, bad_url, bad_title in [
            ("IndexBox", "https://indexbox.io/report", "Refinery Market Size and Share Forecast 2032"),
            ("WLWT", "https://wlwt.com/news", "Ammonia leak at cold storage facility"),
            ("Adda247", "https://adda247.com/current-affairs", "Hydrogen policy update"),
            ("simplywall.st", "https://simplywall.st/stocks", "Industrial stock price target update"),
            ("openPR.com", "https://www.openpr.com/news", "UT sensor CAGR 12% through 2031"),
            ("Yahoo Finance", "https://finance.yahoo.com/news", "Shares bought by fund"),
            ("Crunchbase", "https://www.crunchbase.com/organization/foo", "FooTech - Crunchbase"),
            ("Arise News", "https://arise.tv/news", "Nigeria P&ID arbitration court ruling"),
        ]:
            res = kaynak_kalitesi.haber_kaynagi_degerlendir(bad_pub, bad_url, bad_title, strict_allowlist=True)
            self.assertFalse(res["gecerli"], msg=f"Engellenmeliydi: {bad_pub} | {bad_title}")

        for good_pub, good_url, good_title in [
            ("Inspectioneering", "https://inspectioneering.com/journal", "Phased Array UT Inspection of High-Temp Piping"),
            ("Industrial Cyber", "https://industrialcyber.co/ot", "Claroty Expands OT Asset Visibility"),
            ("Tech.eu", "https://tech.eu/2026/example", "Robotics Startup Raises EUR 15M Series A"),
            ("ChemEngOnline", "https://www.chemengonline.com/x", "Refinery Decarbonization Unit"),
            ("Energy-Storage.News", "https://www.energy-storage.news/x", "Thermal Storage Pilot"),
        ]:
            res = kaynak_kalitesi.haber_kaynagi_degerlendir(good_pub, good_url, good_title, strict_allowlist=True)
            self.assertTrue(res["gecerli"], msg=f"Kabul edilmeliydi: {good_pub}")
            self.assertEqual(res["tier"], 1)

        self.assertEqual(kaynak_kalitesi.yayinci_normallestir("Bloomberg.com"), "Bloomberg")
        self.assertEqual(kaynak_kalitesi.yayinci_normallestir("pv magazine Global"), "pv magazine")
        self.assertFalse(kaynak_kalitesi.akademik_yayin_uygun_mu("Probiotic sourdough bread microbiota study"))
        self.assertTrue(kaynak_kalitesi.akademik_yayin_uygun_mu("High temperature ultrasonic thickness corrosion monitoring in refinery piping"))

    def test_poc_startup_vendor_search_modes_differentiate_candidates(self):
        baglam = "Tüpraş rafinerisinde yüksek sıcaklık boru hattında ultrasonik korozyon ve NDT muayene"
        an_startup = kesif.baglamdan_sorgu_uret(baglam, arama_modu="startup")
        an_poc = kesif.baglamdan_sorgu_uret(baglam, arama_modu="poc")
        an_vendor = kesif.baglamdan_sorgu_uret(baglam, arama_modu="vendor")

        for an in (an_startup, an_poc, an_vendor):
            for q in an["dis_sorgular"]:
                self.assertNotIn("tüpraş", q.lower())
                self.assertIn("market size", q.lower())
        self.assertFalse(any("startup" in q.lower() and "vendor" in q.lower() for q in an_vendor["dis_sorgular"]))
        self.assertTrue(any("oem" in q.lower() for q in an_vendor["dis_sorgular"]))
        self.assertTrue(any("pilot" in q.lower() for q in an_poc["dis_sorgular"]))

        res_startup = kesif._katalogdan_eslestir(an_startup, baglam, radar)
        res_poc = kesif._katalogdan_eslestir(an_poc, baglam, radar)
        res_vendor = kesif._katalogdan_eslestir(an_vendor, baglam, radar)

        self.assertTrue(res_startup and res_poc and res_vendor)
        self.assertIn("startup", res_startup[0]["uygun_modlar"])
        self.assertIn("poc", res_poc[0]["uygun_modlar"])
        self.assertIn("vendor", res_vendor[0]["uygun_modlar"])
        # Kısa 'ut' etiketi alakasız kelimelerde yanlış pozitif üretmemeli
        self.assertEqual(kesif.aday_olgunluk_sinifla({"asama": "Series F", "kurulus": 2015, "trl": "TRL 9"})["cozum_tipi"], "olgun_vendor")
        self.assertEqual(kesif.aday_olgunluk_sinifla({"asama": "Seed", "kurulus": 2022, "trl": "TRL 7-8"})["cozum_tipi"], "startup")

    def test_all_configured_rss_sources_and_radar_references_clean(self):
        kaynak_d = json.loads((KOK / "data" / "kesif_kaynaklari.json").read_text(encoding="utf-8"))
        urls = {a["url"] for a in kaynak_d["akislar"]}
        for dead in (
            "https://www.therobotreport.com/feed/",
            "https://inspectioneering.com/feed",
            "https://www.automationworld.com/rss.xml",
        ):
            self.assertNotIn(dead, urls)

        atlas_d = json.loads((KOK / "data" / "atlas_data.json").read_text(encoding="utf-8"))
        bad_pubs = {"IndexBox", "WLWT", "Adda247", "simplywall.st", "openPR.com", "Yahoo Finance", "Facebook"}
        for n in atlas_d["news"]:
            self.assertNotIn(n.get("publisher"), bad_pubs)

        radar_db = radar.db_yukle()["kayitlar"]
        for slug, rec in radar_db.items():
            for s in rec.get("kaynaklar", []):
                self.assertIn(s.get("tier"), (1, 2), msg=f"Geçersiz tier: {slug}")
                self.assertNotIn(s.get("url", "").rstrip("/"), ("https://www.prnewswire.com", "https://www.geekwire.com", "https://www.spe.org"))

    def test_otomatik_scout_word_boundary_classifier_no_ics_false_positive(self):
        # 'ics' alt dizesi robotics/analytics/ultrasonics/diagnostics/acoustics içinde ASLA ot-siber tetiklememeli
        self.assertNotEqual(
            web_app._on_alan_tahmin_et("high temperature ultrasonics acoustics diagnostics analytics for pipeline")[0],
            "ot-siber",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("quadruped autonomous inspection robot and confined space drone")[0],
            "robotik-drone",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("lorawan wirelesshart valve position sensor energy harvesting")[0],
            "iiot-sensor",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("computer vision cctv rtsp ppe detection workplace safety ai")[0],
            "goruntu-ai",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("3d digital twin laser scanning point cloud p&id dexpi")[0],
            "dijital-ikiz-3d",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("maintenance copilot frontline worker rag prompt injection llm security")[0],
            "bilgi-ai",
        )
        self.assertEqual(
            web_app._on_alan_tahmin_et("passive ot security iec 62443 data diode scada security")[0],
            "ot-siber",
        )

    def test_fuzzy_brand_prefix_matches_portfoy_ionix(self):
        es = radar.eslesme_bul("Ionix Advanced Technologies")
        self.assertTrue(any(e[0] == "portföy" and e[1] == "Ionix" for e in es))

    def test_verified_50plus_net_new_startup_pool_quality(self):
        havuz = kesif.havuz_yukle().get("adaylar", {})
        self.assertGreaterEqual(len(havuz), 50)
        tamam = [v for v in havuz.values() if v.get("durum") == "tamam"]
        self.assertEqual(len(tamam), len(havuz))
        self.assertTrue(all(v.get("alan") in radar.ALANLAR for v in tamam))
        self.assertTrue(all(bool(v.get("poc_fark_notu")) for v in tamam))
        # ot-siber yığılması çözülmüş olmalı (%30 altında dengeli dağılım)
        ot_oran = sum(1 for v in tamam if v.get("alan") == "ot-siber") / len(tamam)
        self.assertLess(ot_oran, 0.30)
        # Tüpraş Ventures mevcut portföy şirketleri (ör. Syzygy Plasmonics) havuzda olmamalı
        tv_names = {radar.normalize(x["ad"]) for x in fincept_intel.TUPRAS_VENTURES_PORTFOY}
        for v in tamam:
            self.assertNotIn(radar.normalize(v["ad"]), tv_names)

    def test_asya_ut_prob_coklu_ajan_ayristirma_ve_filtre(self):
        import kesif_orkestrator

        prompt = "Tüpraş İzmit için UT ölçüm probu üreten startup vendorları tara ASYA pazarında"
        plan = kesif_orkestrator.prompt_ayristir(prompt, "", "tumu", kesif)
        self.assertEqual(plan["bolge_bilgisi"]["kod"], "asya")
        self.assertEqual(plan["etkin_mod"], "hibrit_startup_vendor")
        # Gizlilik kalkanı: dış sorgularda iç terim kesinlikle bulunmamalı
        for sq in plan["web_sorgular"] + [plan["haber_sorgusu"]]:
            self.assertNotIn("tüpraş", sq.lower())
            self.assertNotIn("tupras", sq.lower())
            self.assertNotIn("izmit", sq.lower())

        # Katalog alt-ajanı: Asya UT/NDT şirketleri ana listede, BK/ABD şirketleri küresel referansta olmalı
        bolgesel, kuresel_ref, log1 = kesif_orkestrator._ajan1_katalog_tara(plan, prompt, kesif, radar)
        adlar = [a["ad"] for a in bolgesel]
        for beklenen in ("Detect Technologies", "Japan Probe", "HiBot", "Planys Technologies", "Doppler Electronic Technologies"):
            self.assertIn(beklenen, adlar, msg=f"Asya aday listesinde eksik: {beklenen}")
        asya_ulkeler = set(plan["bolge_bilgisi"]["ulkeler"])
        for a in bolgesel:
            self.assertIn(a["ulke"], asya_ulkeler)
        for kr in kuresel_ref:
            self.assertNotIn(kr["ulke"], asya_ulkeler)
        self.assertEqual(log1["token"], 0)

    def test_sqlite_oturum_taslak_ve_drive_senkron(self):
        import veritabani

        with tempfile.TemporaryDirectory() as tmp:
            t_path = Path(tmp)
            db_p = t_path / "test_radar.sqlite3"
            ayar_p = t_path / "test_ayar.json"
            drive_d = t_path / "drive_yedek"

            sonuc = {
                "tarih": "2026-12-26T16:40:00",
                "analiz": {
                    "temiz_baglam": "UT ölçüm probu ASYA",
                    "kategori_kodu": "ut_ndt_korozyon",
                    "arama_modu": "tumu",
                    "etkin_arama_modu": "hibrit_startup_vendor",
                },
                "bolge_bilgisi": {"kod": "asya", "etiket": "Asya / APAC Pazarı"},
                "adaylar": [{"ad": "Japan Probe", "domain": "jp-probe.com", "ulke": "Japonya"}],
                "canli_ipuclari": [],
                "alt_ajanlar": [{"kod": "ajan1_katalog", "ad": "Ajan-1", "bulunan": 1, "sure_ms": 12, "token": 0, "durum": "tamam", "ozet": "OK"}],
                "token_kullanimi": 0,
                "sure_ms": 20,
            }
            ot_id = veritabani.oturum_kaydet(sonuc, ham_baglam="UT ölçüm probu ASYA", db_yolu=db_p)
            son_ot = veritabani.son_oturum_getir(db_yolu=db_p)
            self.assertIsNotNone(son_ot)
            self.assertEqual(son_ot["oturum_id"], ot_id)
            self.assertEqual(son_ot["adaylar"][0]["ad"], "Japan Probe")

            veritabani.taslak_kaydet(
                {"url": "https://www.jp-probe.com", "ad": "Japan Probe", "lens": "inovasyon", "form": {"st_ad": "Japan Probe"}},
                db_yolu=db_p,
            )
            aktif = veritabani.taslak_getir("aktif", db_yolu=db_p)
            self.assertIsNotNone(aktif)
            self.assertEqual(aktif["ad"], "Japan Probe")
            self.assertEqual(aktif["form"]["st_ad"], "Japan Probe")

            # Güvenlik: geçersiz webhook reddedilmeli, geçerli secret maskelenmeli
            with self.assertRaises(ValueError):
                veritabani.ayarlar_kaydet({"apps_script_webhook_url": "http://evil.example.com/hook"}, ayar_yolu=ayar_p)
            maskeli = veritabani.ayarlar_kaydet(
                {"gemini_api_key": "AIzaSyTEST12345678", "drive_klasoru": str(drive_d)},
                ayar_yolu=ayar_p,
            )
            self.assertTrue(maskeli["gemini_anahtar_var"])
            self.assertTrue(maskeli["gemini_api_key"].startswith("••••"))

            # Drive klasör yedeklemesi
            senk = veritabani.bulut_senkronla(
                radar_mod=radar,
                kesif_mod=kesif,
                hedef="drive",
                db_yolu=db_p,
                ayar_yolu=ayar_p,
            )
            self.assertTrue(senk["ok"])
            self.assertTrue((drive_d / "radar_veritabani.sqlite3").exists())
            self.assertTrue((drive_d / "kesif_oturumlari.json").exists())
            self.assertTrue((drive_d / "aday_havuzu.json").exists())


if __name__ == "__main__":
    unittest.main()
