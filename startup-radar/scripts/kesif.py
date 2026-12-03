#!/usr/bin/env python3
"""
kesif.py - Keşif, Bağlam Odaklı Otomatik Startup Arama & Periyodik Tarama Motoru.

Özellikler:
1. Bağlam Odaklı Anlık Startup Arama (Rafineri, GES/RES, Boru Hattı, Tank Çiftliği, OT):
   - Türkçe/İngilizce saha ihtiyacını (ör. "rafineride yüksek sıcaklık UT ölçüm probu" veya
     "GES sahalarında termal drone ile panel hotspot tespiti") analiz eder.
   - CONSTRAINTS.md Gizlilik Kalkanı: İç kurum/lokasyon adlarını (Tüpraş, Koç, Entek, İzmit vb.)
     dış arama sorgularından %100 temizler.
   - 3 Katmanlı Keşif:
     a) Endüstriyel Deep-Tech Startup Bilgi Tabanı (UT/NDT probları, GES/Solar, ATEX Robot/Drone,
        OGI/Akustik Kaçak, Eşanjör/Tank Muayene, OT Siber Güvenlik, Kestirimci Bakım, Karbon/Su)
     b) Canlı Açık Web & Haber Arama (Google News RSS, Bing News RSS, OpenAlex Spin-off/Akademik API)
     c) Otomatik Aday Havuzu & Canlı OSINT/Web Ön Puanlama entegrasyonu
2. Periyodik Otomatik Tarama Zamanlayıcısı (Background Daemon + Manuel Tetikleme):
   - Seçili teknoloji/ihtiyaç profillerini belirlenen saat aralığında (ör. her 12/24 saatte bir)
     otomatik tarar, yeni keşfedilen startup adaylarını havuza ekleyip ön skorlarını hesaplar.
3. Toplu URL değerlendirme, RSS haber akışları ve Antigravity ajan kuyruğu.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import atlas_intel
except Exception:  # pragma: no cover
    atlas_intel = None  # type: ignore

KOK = Path(__file__).resolve().parent.parent
DATA = KOK / "data"
HAVUZ_JSON = DATA / "aday_havuzu.json"
KUYRUK_JSON = DATA / "kuyruk.json"
KAYNAK_JSON = DATA / "kesif_kaynaklari.json"
PERIYODIK_JSON = DATA / "periyodik_tarama.json"

KILIT = threading.RLock()
_POOL = ThreadPoolExecutor(max_workers=3, thread_name_prefix="kesif")
_POOL_HABER = ThreadPoolExecutor(max_workers=4, thread_name_prefix="haber")
_PERIYODIK_THREAD: threading.Thread | None = None

CVC_AGIRLIK = {
    "asama_degerleme_uyumu": 25,
    "stratejik_sinerji": 25,
    "sendikasyon_kalitesi": 20,
    "teknolojik_hendek_moat": 15,
    "cikis_exit_potansiyeli": 15,
}

# CONSTRAINTS.md Gizlilik Kalkanı: Dış arama motorlarına ASLA gönderilmeyecek iç terimler
IC_GIZLI_TERIMLER = [
    r"\btüpraş\w*\b",
    r"\btupras\w*\b",
    r"\bkoç\s+holding\b",
    r"\bkoc\s+holding\b",
    r"\bkoç\b",
    r"\bkoc\b",
    r"\bentek\w*\b",
    r"\baygaz\w*\b",
    r"\bopet\w*\b",
    r"\bizmit\s+rafineri\w*\b",
    r"\bizmir\s+rafineri\w*\b",
    r"\bkırıkkale\s+rafineri\w*\b",
    r"\bkirikkale\s+rafineri\w*\b",
    r"\bbatman\s+rafineri\w*\b",
    r"\baliağa\b",
    r"\baliaga\b",
    r"\bkörfez\b",
    r"\bkorfez\b",
    r"\bkoçdiligence\b",
    r"\bbt\s*port\b",
]

VARSAYILAN_KAYNAKLAR = {
    "akislar": [
        {"ad": "The Robot Report", "url": "https://www.therobotreport.com/feed/"},
        {"ad": "TechCrunch Startups", "url": "https://techcrunch.com/category/startups/feed/"},
        {"ad": "SecurityWeek", "url": "https://www.securityweek.com/feed/"},
        {"ad": "Canary Media", "url": "https://www.canarymedia.com/rss.rss"},
        {"ad": "CleanTechnica", "url": "https://cleantechnica.com/feed/"},
        {"ad": "Power Magazine", "url": "https://www.powermag.com/feed/"},
        {"ad": "Bioenergy International", "url": "https://bioenergyinternational.com/feed/"},
        {"ad": "TechCrunch Climate", "url": "https://techcrunch.com/category/climate/feed/"},
        {"ad": "Energy Storage News", "url": "https://www.energy-storage.news/feed/"},
        {"ad": "pv magazine", "url": "https://www.pv-magazine.com/feed/"},
        {"ad": "Utility Dive", "url": "https://www.utilitydive.com/feeds/news/"},
        {"ad": "ESG Today", "url": "https://www.esgtoday.com/feed/"},
        {"ad": "Fuel Cells Works", "url": "https://fuelcellsworks.com/feed/"},
        {"ad": "Chemical Engineering Online", "url": "https://www.chemengonline.com/feed/"},
        {"ad": "Hydrogen Central", "url": "https://hydrogen-central.com/feed/"},
        {"ad": "Offshore Energy", "url": "https://www.offshore-energy.biz/feed/"},
        {"ad": "Sifted Climate Tech", "url": "https://sifted.eu/feed"},
        {"ad": "Latitude Media", "url": "https://www.latitudemedia.com/feed/"},
        {"ad": "Carbon Brief", "url": "https://www.carbonbrief.org/feed/"},
        {"ad": "Hydrogen Europe", "url": "https://hydrogeneurope.eu/feed/"},
        {"ad": "SAF Investor", "url": "https://www.safinvestor.com/feed/"},
        {"ad": "gasworld", "url": "https://www.gasworld.com/feed/"},
    ],
    "anahtar_kelimeler": [
        "refinery", "petrochemical", "oil and gas", "atex", "hazardous", "inspection robot",
        "inspection drone", "ot security", "industrial cybersecurity", "ics security",
        "predictive maintenance", "industrial iot", "wireless sensor", "ndt", "corrosion",
        "leak detection", "digital twin", "edge ai", "industrial ai", "autonomous robot",
        "ultrasonic thickness", "solar inspection", "photovoltaic",
        "hydrogen", "electrolyzer", "ccus", "carbon capture", "saf", "e-fuel",
        "thermal storage", "cbam", "rfnbo", "membrane", "decarbonization",
    ],
}

# ---------------------------------------------------------------- Bağlam Sözlüğü & Endüstriyel Bilgi Tabanı
# Saha ihtiyaçlarını (Rafineri, GES, Boru Hattı, Tank, Eşanjör, OT vb.) teknik arama sorgularına çeviren kurallar
BAGLAM_KURAL_SETI = [
    {
        "kod": "ut_ndt_korozyon",
        "baslik": "UT Ölçüm Probu, Ultrasonik Et Kalınlığı & Korozyon İzleme (NDT)",
        "tetikleyiciler": [
            "ut", "ultrasonik", "ultrasonic", "prob", "probe", "kalınlık", "kalinlik", "thickness",
            "ndt", "tahribatsız", "tahribatsiz", "korozyon", "corrosion", "emat", "paut", "phased array",
            "waveguide", "boru et", "wall loss", "erosion", "erozyon", "cui", "izolasyon altı",
        ],
        "alan": "ndt-muayene",
        "sorgular": [
            "ultrasonic thickness sensor wireless probe corrosion monitoring startup",
            "non-destructive testing ultrasonic probe high temperature pipeline inspection",
        ],
        "saha_ipucu": "Rafineri boru hatları ve basınçlı kaplarda yüksek sıcaklık (250°C–550°C), ATEX Zone 1/2 sertifikası ve kuru temas / kalıcı RFID-kablosuz prob mimarisi kritiktir.",
    },
    {
        "kod": "ges_solar_yenilenebilir",
        "baslik": "GES (Güneş Enerji Santrali) & Rüzgar Türbini Otonom Muayene / Analitik",
        "tetikleyiciler": [
            "ges", "güneş", "gunes", "solar", "pv", "fotovoltaik", "photovoltaic", "panel",
            "hotspot", "termal drone", "inverter", "santral", "res", "rüzgar", "ruzgar", "wind turbine",
            "kanat", "blade", "el görüntüleme", "electroluminescence",
        ],
        "alan": "robotik-drone",
        "sorgular": [
            "solar PV inspection thermal drone anomaly detection startup",
            "photovoltaic plant electroluminescence hotspot AI software",
        ],
        "saha_ipucu": "GES/RES sahalarında ATEX zorunluluğu genellikle yoktur (Muaf); IEC 62446-3 termal uyumluluğu, dizi/string bazlı arıza haritalama ve SCADA entegrasyonu önceliklidir.",
    },
    {
        "kod": "gaz_kacak_akustik_ogi",
        "baslik": "Akustik Kamera, Optik Gaz Görüntüleme (OGI) & Buhar/Metan Kaçağı",
        "tetikleyiciler": [
            "kaçak", "kacak", "leak", "gaz", "gas", "metan", "methane", "voc", "hidrojen",
            "buhar", "steam", "kondenstop", "akustik", "acoustic", "ogi", "termal kamera", "tdlas", "lidar",
            "emisyon", "emission", "ldar", "flanş", "flans", "vana",
        ],
        "alan": "iiot-sensor",
        "sorgular": [
            "optical gas imaging acoustic leak detection camera industrial startup",
            "methane VOC fugitive emissions TDLAS LiDAR sensor refinery",
        ],
        "saha_ipucu": "Kaçak tespitinde ATEX Zone 1/2 uyumu, rüzgar/arka plan gürültüsü altında ml/dk veya g/saat debimetrik kantifikasyon ve LDAR raporlama yeteneği aranır.",
    },
    {
        "kod": "atex_robot_drone_kapali_alan",
        "baslik": "ATEX Saha Robotu, Kapalı Alan (Tank/Kazan/Baca) Drone & Manyetik Tırmanıcı",
        "tetikleyiciler": [
            "robot", "drone", "uav", "rov", "bacaklı", "quadruped", "paletli", "crawler",
            "tank", "kazan", "baca", "flare", "kapalı alan", "confined space", "iskele", "scaffolding",
            "tırmanan", "climbing", "manyetik", "magnetic", "devriye", "manometre", "atex",
        ],
        "alan": "robotik-drone",
        "sorgular": [
            "ATEX Zone 1 inspection robot quadruped magnetic crawler startup",
            "confined space tank inspection drone ultrasonic payload",
        ],
        "saha_ipucu": "Tank/kolon içi veya iskele kurulumunu ortadan kaldıran (rope/scaffold-free) muayenede temaslı UT prob taşıyabilme ve ATEX Zone 1/2 sertifikası belirleyicidir.",
    },
    {
        "kod": "esanjor_firin_boru_ici",
        "baslik": "Eşanjör, Fırın Borusu (Furnace Tube) & Boru İçi Akıllı Pig / Muayene",
        "tetikleyiciler": [
            "eşanjör", "esanjor", "heat exchanger", "fırın", "firin", "furnace", "heater",
            "fouling", "tıkanıklık", "tikaniklik", "kireçlenme", "boru içi", "in-line", "pig", "pigging",
            "demet", "bundle", "iris", "eddy current", "girdap akımı",
        ],
        "alan": "ndt-muayene",
        "sorgular": [
            "heat exchanger tube inspection fouling monitoring startup",
            "furnace tube internal crawler ultrasonic pigging inspection",
        ],
        "saha_ipucu": "Duruş (turnaround) süresini kısaltmak için eşanjör tüp demetlerinde hızlı IRIS/Eddy-Current/Akustik muayene ve fırın borularında korozyon/fouling tahmini kritiktir.",
    },
    {
        "kod": "ot_siber_guvenlik",
        "baslik": "OT / ICS / SCADA Siber Güvenlik, Varlık Envanteri & Güvenli Uzaktan Erişim",
        "tetikleyiciler": [
            "siber", "cyber", "ot", "ics", "scada", "dcs", "plc", "modbus", "opc", "purdue",
            "güvenlik duvarı", "firewall", "anomali", "zero trust", "uzaktan erişim", "iec 62443", "nis2",
        ],
        "alan": "ot-siber",
        "sorgular": [
            "OT cybersecurity ICS SCADA passive asset discovery startup",
            "industrial network anomaly detection IEC 62443 on-premise",
        ],
        "saha_ipucu": "PLC/DCS döngüsünü bozmayan %100 pasif (SPAN/TAP) dinleme ve KoçDiligence/BT Port kuralları gereği air-gapped (dış bulutsuz) çalışma şarttır.",
    },
    {
        "kod": "kestirimci_bakim_ai_ikiz",
        "baslik": "Kestirimci Bakım, Döner Ekipman (Pompa/Kompresör) & Proses Dijital İkizi",
        "tetikleyiciler": [
            "kestirimci", "predictive", "bakım", "maintenance", "titreşim", "vibration",
            "pompa", "pump", "kompresör", "compressor", "türbin", "rulman", "bearing",
            "dijital ikiz", "digital twin", "anomali", " zaman serisi", "time series", "historian", "rbi",
        ],
        "alan": "endustriyel-ai",
        "sorgular": [
            "industrial predictive maintenance rotating equipment vibration AI startup",
            "process industry digital twin time series analytics on-premise",
        ],
        "saha_ipucu": "Mevcut OSIsoft PI / Honeywell / SAP PM altyapısıyla OPC-UA veya REST üzerinden konuşabilen, yanlış alarm oranı düşük fizik-destekli (hybrid AI) modeller tercih edilir.",
    },
    {
        "kod": "hidrojen_elektroliz",
        "baslik": "Hidrojen Ekonomisi, Elektrolizör (PEM/AEM/SOEC) & Amonyak/H₂ Taşıma",
        "tetikleyiciler": [
            "hidrojen", "hydrogen", "h2", "elektroliz", "electrolyzer", "electrolysis",
            "pem", "aem", "soec", "yeşil hidrojen", "green hydrogen", "amonyak", "ammonia", "rfnbo",
        ],
        "alan": "enerji-dekarb",
        "sorgular": [
            "green hydrogen electrolyzer PEM AEM SOEC startup",
            "industrial clean hydrogen production ammonia cracking technology",
        ],
        "saha_ipucu": "AB RFNBO (≤3,38 kgCO₂e/kg H₂) saatlik yenilenebilir eşleşme kriteri, elektrolizör spesifik enerji tüketimi (kWh/kg) ve mevcut rafineri hidrojen şebekesine entegrasyon kritiktir.",
    },
    {
        "kod": "ccus_karbon_yakalama",
        "baslik": "CCUS, Karbon Yakalama (Baca Gazı / DAC / Membran) & CO₂ Kullanımı",
        "tetikleyiciler": [
            "ccus", "ccs", "karbon yakalama", "carbon capture", "co2", "dac",
            "direct air capture", "karbon", "baca gazı", "flue gas", "mineralizasyon", "cbam",
        ],
        "alan": "enerji-dekarb",
        "sorgular": [
            "point source carbon capture flue gas CCUS startup",
            "CO2 capture utilization mineralization industrial decarbonization",
        ],
        "saha_ipucu": "Rafineri FCC/SMR seyreltik baca gazlarında ($40–120/tCO₂ bandı) rejenerasyon ısısı ihtiyacı, amin kaybı/korozyon direnci ve CBAM maliyet avantajı değerlendirilir.",
    },
    {
        "kod": "saf_dusuk_karbon_yakit",
        "baslik": "Düşük Karbonlu Yakıtlar (SAF, HEFA, AtJ, e-SAF, e-Metanol)",
        "tetikleyiciler": [
            "saf", "e-yakıt", "e-fuel", "e-metanol", "e-methanol", "biyoyakıt", "biofuel",
            "hefa", "atj", "havacılık yakıtı", "sustainable aviation", "fischer-tropsch", "refueleu", "corsia",
        ],
        "alan": "enerji-dekarb",
        "sorgular": [
            "sustainable aviation fuel SAF AtJ e-SAF production startup",
            "power-to-liquids e-methanol synthetic fuel catalyst technology",
        ],
        "saha_ipucu": "ReFuelEU Aviation (2030 %6 SAF / %1,2 sentetik alt hedefi) ve ICAO CORSIA (≥%10 azaltım) uyumu ile mevcut hidro-işleme ünitelerine co-processing uygunluğu önceliklidir.",
    },
    {
        "kod": "endustriyel_verimlilik_ayristirma",
        "baslik": "Endüstriyel Verimlilik, Membran Ayrıştırma & Proses Isı Geri Kazanımı",
        "tetikleyiciler": [
            "membran", "membrane", "ayrıştırma", "separation", "desalination", "tuzsuzlaştırma",
            "atık ısı", "waste heat", "orc", "verimlilik", "efficiency", "jeotermal", "geothermal",
        ],
        "alan": "enerji-dekarb",
        "sorgular": [
            "industrial membrane separation waste heat recovery startup",
            "process intensification chemical separation low energy technology",
        ],
        "saha_ipucu": "Distilasyon/kurutma yerine membran veya gelişmiş ayırma kullanarak spesifik buhar/elektrik tüketimini düşüren ve mevcut boru hattına modüler eklenen çözümler aranır.",
    },
    {
        "kod": "enerji_depolama_isi",
        "baslik": "Termal Enerji Depolama (TES), Endüstriyel Isı Pompası & LDES",
        "tetikleyiciler": [
            "termal depolama", "thermal storage", "ısı bataryası", "heat battery", "ısı pompası",
            "heat pump", "endüstriyel ısı", "industrial heat", "ldes", "enerji depolama", "energy storage", "batarya",
        ],
        "alan": "enerji-dekarb",
        "sorgular": [
            "industrial thermal energy storage heat battery high temperature steam startup",
            "industrial high temperature heat pump long duration storage",
        ],
        "saha_ipucu": "Rafineri proses buharı (150°C–1000°C+) için yenilenebilir elektrikle şarj olan termal batarya / yüksek sıcaklık ısı pompası CAPEX ve pik tarife arbitrajı ile analiz edilir.",
    },
]

# Saha ihtiyaçlarına anında, yüksek doğruluklu ve gerçek startup domain'leriyle yanıt veren Küratörlü Endüstriyel Katalog
ENDUSTRIYEL_STARTUP_KATALOGU = [
    # --- 1. UT ÖLÇÜM PROBU / ULTRASONİK KALINLIK / NDT SENSÖRLERİ ---
    {
        "ad": "Ionix Advanced Technologies",
        "web": "https://ionixadvancedtechnologies.co.uk",
        "ulke": "Birleşik Krallık",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "yüksek sıcaklık", "kalınlık", "korozyon", "atex", "ndt", "paut"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "Leeds Üniversitesi spin-off'u;專利 piezoelektrik seramikleriyle -55°C ile +550°C arası aşırı sıcaklıklarda çalışan kalıcı ve el tipi ultrasonik et kalınlığı (UT) ölçüm probları ve korozyon izleme sensörleri üretir.",
    },
    {
        "ad": "Inductosense",
        "web": "https://www.inductosense.com",
        "ulke": "Birleşik Krallık",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "kablosuz", "kalınlık", "korozyon", "cui", "izolasyon altı", "atex", "ndt"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "Bristol Üniversitesi spin-off'u; WAND sistemi ile boru üzerine yapıştırılan pilsiz, kablosuz RFID tabanlı ince film ultrasonik kalınlık (UT) problarıyla izolasyon sökmeden saniyeler içinde et kalınlığı ölçümü sağlar.",
    },
    {
        "ad": "Sensorlink",
        "web": "https://www.sensorlink.no",
        "ulke": "Norveç",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "kalınlık", "korozyon", "erozyon", "boru", "atex", "ndt"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "NTNU spin-off'u; UltraMonit ve PipeMonit non-intrusive ultrasonik dizilim problarıyla boru hatlarında 0.01 mm hassasiyetle iç korozyon ve erozyon kaynaklı et kalınlığı kaybını sürekli izler.",
    },
    {
        "ad": "Tribosonics",
        "web": "https://www.tribosonics.com",
        "ulke": "Birleşik Krallık",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "aşınma", "kalınlık", "sensör", "triboloji", "ndt", "kompresör"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 8",
        "neden_uygun": "Gömülü ultrasonik dalga kılavuzu (waveguide) ve akustik sensör problarıyla yüksek basınç/sıcaklık altındaki ekipmanlarda aşınma, film kalınlığı ve korozyonu gerçek zamanlı ölçer.",
    },
    {
        "ad": "Dolphitech",
        "web": "https://www.dolphitech.com",
        "ulke": "Norveç",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "ndt", "matris", "2d", "3d", "korozyon", "kompozit", "boru"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "DolphiCam 2D matris dizilimli (TRM) ultrasonik NDT prob platformu ile metal ve kompozit yüzeylerde yüksek çözünürlüklü 3B korozyon haritalaması ve delaminasyon tespiti yapar.",
    },
    {
        "ad": "Guided Ultrasonics (GUL)",
        "web": "https://www.guided-ultrasonics.com",
        "ulke": "Birleşik Krallık",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "guided wave", "kılavuzlu dalga", "boru", "korozyon", "cui", "atex", "ndt"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 9",
        "neden_uygun": "Imperial College London spin-off'u; Wavemaker ve gPIMS kılavuzlu ultrasonik dalga (Guided Wave UT) bilezik problarıyla tek noktadan onlarca metre boru hattını CUI ve korozyona karşı tarar.",
    },
    {
        "ad": "Sonomatic",
        "web": "https://sonomatic.com",
        "ulke": "Birleşik Krallık",
        "kategori": "ut_ndt_korozyon",
        "alan": "ndt-muayene",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "tofd", "paut", "robotik ndt", "korozyon", "tank", "boru"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 9",
        "neden_uygun": "İleri seviye TOFD, Phased Array UT (PAUT) probları ve manyetik tarayıcılarla rafineri basınçlı kaplarında ve yüksek sıcaklık boru hatlarında korozyon haritalaması sunar.",
    },
    {
        "ad": "Voliro",
        "web": "https://voliro.com",
        "ulke": "İsviçre",
        "kategori": "ut_ndt_korozyon",
        "alan": "robotik-drone",
        "etiketler": ["ut", "ultrasonik", "prob", "probe", "drone", "emat", "kalınlık", "iskele", "yüksekte", "ndt", "baca", "tank"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "ETH Zürich spin-off'u; 360° eğimli (omni-directional) uçuş mimarisiyle yüksek baca, tank ve boru raflarına fiziksel temas kurarak yüksek sıcaklık UT (260°C), EMAT ve DFT probuyla iskele kurmadan kalınlık ölçer.",
    },
    # --- 2. GES (GÜNEŞ ENERJİ SANTRALİ) & RÜZGAR MUAYENE ---
    {
        "ad": "Raptor Maps",
        "web": "https://raptormaps.com",
        "ulke": "ABD",
        "kategori": "ges_solar_yenilenebilir",
        "alan": "robotik-drone",
        "etiketler": ["ges", "güneş", "solar", "pv", "panel", "hotspot", "termal drone", "dijital ikiz", "anomali"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "MIT çıkışlı; GES sahalarında termal drone uçuşlarından gelen görüntüleri IEC 62446-3 standardında analiz ederek dizi/string/modül bazında hotspot, diyot ve inverter kayıplarını finansal (MWh/EUR) etkiyle raporlar.",
    },
    {
        "ad": "Above Surveying",
        "web": "https://www.abovesurveying.com",
        "ulke": "Birleşik Krallık",
        "kategori": "ges_solar_yenilenebilir",
        "alan": "robotik-drone",
        "etiketler": ["ges", "güneş", "solar", "pv", "panel", "hotspot", "termal", "mikro çatlak", "drone"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "SolarGain platformu ile büyük ölçekli GES santrallerinde termografik drone muayenesi, görsel kusur tespiti ve mobil saha bakım iş emri takibi sunar.",
    },
    {
        "ad": "Sitemark",
        "web": "https://www.sitemark.com",
        "ulke": "Belçika",
        "kategori": "ges_solar_yenilenebilir",
        "alan": "robotik-drone",
        "etiketler": ["ges", "güneş", "solar", "pv", "panel", "termal", "drone", "santral", "anomali"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Avrupa merkezli; GES kurulum ve işletme (O&M) aşamalarında yapay zekâ tabanlı termal drone analitiği ile hücre/modül arızalarını kök nedenine göre sınıflandırır.",
    },
    {
        "ad": "Daylight Diagnostics (Heliolytics)",
        "web": "https://www.zeitview.com",
        "ulke": "ABD",
        "kategori": "ges_solar_yenilenebilir",
        "alan": "robotik-drone",
        "etiketler": ["ges", "güneş", "solar", "pv", "rüzgar", "res", "el görüntüleme", "termal", "kanat"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "GES ve RES (rüzgar) portföyleri için hava tabanlı termal, elektrolüminesans (EL) mikro-çatlak tespiti ve türbin kanadı hasar analitiği sağlar.",
    },
    # --- 3. GAZ KAÇAĞI / AKUSTİK KAMERA / OGI ---
    {
        "ad": "Distran",
        "web": "https://distran.ch",
        "ulke": "İsviçre",
        "kategori": "gaz_kacak_akustik_ogi",
        "alan": "iiot-sensor",
        "etiketler": ["kaçak", "gaz", "buhar", "akustik", "kamera", "ultrasonik", "atex", "metan", "hidrojen", "vana"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 9",
        "neden_uygun": "ETH Zürich spin-off'u; Ultra Pro X ATEX akustik kamerası ile basınçlı gaz, hidrojen, vakum ve buhar kaçaklarını uzaktan ses haritası üzerinde gerçek zamanlı görselleştirir.",
    },
    {
        "ad": "Sensia Solutions",
        "web": "https://sensiasolutions.com",
        "ulke": "İspanya",
        "kategori": "gaz_kacak_akustik_ogi",
        "alan": "iiot-sensor",
        "etiketler": ["kaçak", "gaz", "ogi", "termal kamera", "metan", "voc", "atex", "emisyon", "flare"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "UC3M üniversitesi spin-off'u; soğutmasız ve soğutmalı Optik Gaz Görüntüleme (OGI) kameraları ve RedLook AI yazılımıyla 7/24 sabit veya mobil VOC/metan kaçağı ve flare yanma verimi izlemesi yapar.",
    },
    {
        "ad": "QLM Technology",
        "web": "https://qlmtech.com",
        "ulke": "Birleşik Krallık",
        "kategori": "gaz_kacak_akustik_ogi",
        "alan": "iiot-sensor",
        "etiketler": ["kaçak", "metan", "gaz", "tdlas", "lidar", "emisyon", "atex", "kantifikasyon"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 8",
        "neden_uygun": "Kuantum ТDLAS LiDAR gaz görüntüleme kamerası ile sera gazı ve metan sızıntılarını 200 metreye kadar mesafeden 3 boyutlu haritalayıp debi (kg/saat) miktarını ölçer.",
    },
    {
        "ad": "Sorama",
        "web": "https://sorama.eu",
        "ulke": "Hollanda",
        "kategori": "gaz_kacak_akustik_ogi",
        "alan": "iiot-sensor",
        "etiketler": ["akustik", "kamera", "kaçak", "buhar", "basınçlı hava", "titreşim", "robot payload"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "CAM1K akustik kameraları ve otonom robotlara entegre edilen L64 akustik sensör modülleriyle gaz/buhar kaçağı ve mekanik rulman anomalilerini tespit eder.",
    },
    # --- 4. ATEX ROBOT, DRONE & TANK/EŞANJÖR MUAYENE ---
    {
        "ad": "ANYbotics",
        "web": "https://www.anybotics.com",
        "ulke": "İsviçre",
        "kategori": "atex_robot_drone_kapali_alan",
        "alan": "robotik-drone",
        "etiketler": ["robot", "bacaklı", "atex", "devriye", "manometre", "termal", "akustik", "zone 1"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "ETH Zürich spin-off'u; ANYmal X dört bacaklı robotu ile ATEX Zone 1 patlayıcı rafineri sahalarında merdiven çıkarak otonom görsel, termal ve akustik devriye atar.",
    },
    {
        "ad": "Taurob",
        "web": "https://taurob.com",
        "ulke": "Avusturya",
        "kategori": "atex_robot_drone_kapali_alan",
        "alan": "robotik-drone",
        "etiketler": ["robot", "paletli", "atex", "zone 1", "devriye", "gaz", "termal"],
        "atex": "ATEX Zone 1",
        "trl": "TRL 9",
        "neden_uygun": "TotalEnergies ve Equinor ile geliştirilen ATEX Zone 1 sertifikalı paletli otonom denetim robotu.",
    },
    {
        "ad": "Invert Robotics",
        "web": "https://www.invertrobotics.com",
        "ulke": "İrlanda",
        "kategori": "atex_robot_drone_kapali_alan",
        "alan": "robotik-drone",
        "etiketler": ["robot", "tırmanan", "tank", "kapalı alan", "ut", "ndt", "iskele", "vakumlu"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 9",
        "neden_uygun": "Manyetik olmayan (paslanmaz çelik, karbon fiber, kaplamalı) ve çelik depolama tanklarının iç/dış duvarlarına vakumlu/manyetik sistemle tırmanarak UT kalınlık probu ve görsel kamera ile insan girmeden muayene yapar.",
    },
    {
        "ad": "Gecko Robotics",
        "web": "https://www.geckorobotics.com",
        "ulke": "ABD",
        "kategori": "atex_robot_drone_kapali_alan",
        "alan": "robotik-drone",
        "etiketler": ["robot", "tırmanan", "manyetik", "tank", "kazan", "boru", "ut", "ultrasonik", "kalınlık", "ndt"],
        "atex": "ATEX Zone 2",
        "trl": "TRL 9",
        "neden_uygun": "TOKA serisi manyetik duvar tırmanıcı robotları üzerinde çoklu ultrasonik (UT) prob taşıyarak tank, kazan ve kolonlarda dakikada binlerce kalınlık ölçümü alır ve Cantilever dijital ikizinde görselleştirir.",
    },
    {
        "ad": "Flyability",
        "web": "https://www.flyability.com",
        "ulke": "İsviçre",
        "kategori": "atex_robot_drone_kapali_alan",
        "alan": "robotik-drone",
        "etiketler": ["drone", "kapalı alan", "kafesli", "tank", "kazan", "baca", "ut", "lidar", "ndt"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Elios 3 kafesli kapalı alan drone'u; LiDAR haritalama ve yeni nesil UT (ultrasonik kalınlık ölçüm) prob eklentisiyle karanlık tank, fırın ve bacalarda insan girmeden muayene yapar.",
    },
    # --- 5. EŞANJÖR & BORU İÇİ MUAYENE ---
    {
        "ad": "Talcyon",
        "web": "https://www.talcyon.com",
        "ulke": "Singapur",
        "kategori": "esanjor_firin_boru_ici",
        "alan": "ndt-muayene",
        "etiketler": ["eşanjör", "esanjor", "heat exchanger", "boru içi", "akustik", "ndt", "tıkanıklık", "delik"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "APR (Acoustic Pulse Reflectometry) teknolojisiyle eşanjör tüp demetlerinde tüp başına 10 saniyenin altında tıkanıklık, delinme ve et kalınlığı kaybını tespit eder.",
    },
    {
        "ad": "TubeMaster",
        "web": "https://www.tubemaster.com",
        "ulke": "ABD",
        "kategori": "esanjor_firin_boru_ici",
        "alan": "ndt-muayene",
        "etiketler": ["fırın", "reformer", "eşanjör", "katalizör", "boru içi", "muayene"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Rafineri reformer ve fırın tüplerinde iç çap, korozyon ve katalizör dolum/basınç düşümü denetimi için otomatik sensör sistemleri geliştirir.",
    },
    # --- 6. OT SİBER GÜVENLİK & KESTİRİMCİ BAKIM ---
    {
        "ad": "Claroty",
        "web": "https://claroty.com",
        "ulke": "ABD",
        "kategori": "ot_siber_guvenlik",
        "alan": "ot-siber",
        "etiketler": ["ot", "siber", "ics", "scada", "dcs", "plc", "pasif", "uzaktan erişim"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Rafineri DCS/PLC ağlarında %100 pasif derin paket inceleme (DPI), varlık envanteri ve güvenli uzaktan erişim (xDome / CTD / SRA) sağlar.",
    },
    {
        "ad": "Nozomi Networks",
        "web": "https://www.nozominetworks.com",
        "ulke": "ABD",
        "kategori": "ot_siber_guvenlik",
        "alan": "ot-siber",
        "etiketler": ["ot", "siber", "ics", "scada", "anomali", "pasif", "iot"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Guardian sensörleriyle OT ve IoT ağlarında pasif varlık keşfi, zafiyet analizi ve yapay zekâ tabanlı anomali tespiti sunar.",
    },
    {
        "ad": "Cenosco",
        "web": "https://cenosco.com",
        "ulke": "Hollanda",
        "kategori": "kestirimci_bakim_ai_ikiz",
        "alan": "endustriyel-ai",
        "etiketler": ["rbi", "korozyon", "mekanik bütünlük", "ims", "ut", "kalınlık", "sib", "sil"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "Shell ile geliştirilen IMS (Integrity Management System) yazılımıyla UT kalınlık ölçümlerini API 580/581 tabanlı Risk Bazlı Muayene (RBI) ve kalan ömür hesabına dönüştürür.",
    },
    {
        "ad": "Seeq",
        "web": "https://www.seeq.com",
        "ulke": "ABD",
        "kategori": "kestirimci_bakim_ai_ikiz",
        "alan": "endustriyel-ai",
        "etiketler": ["zaman serisi", "historian", "pi", "proses", "kestirimci", "eşanjör", "anomali"],
        "atex": "Muaf / Saha dışı",
        "trl": "TRL 9",
        "neden_uygun": "OSIsoft PI ve DCS zaman serisi verileri üzerinde proses mühendislerinin kod yazmadan eşanjör kirlenmesi, kompresör anomalisi ve enerji kaybı analizi yapmasını sağlar.",
    },
]

# Web aramalarında startup olmayan haber/sosyal/ansiklopedi/pazar yeri domainlerini filtrelemek için hariç tutulanlar
HARIC_DOMAINLER = {
    "google.com", "news.google.com", "bing.com", "msn.com", "yahoo.com", "duckduckgo.com",
    "youtube.com", "linkedin.com", "facebook.com", "twitter.com", "x.com", "instagram.com",
    "reddit.com", "wikipedia.org", "wikidata.org", "github.com", "medium.com", "substack.com",
    "researchgate.net", "sciencedirect.com", "springer.com", "ieee.org", "mdpi.com", "nature.com",
    "elsevier.com", "wiley.com", "tandfonline.com", "arxiv.org", "openalex.org", "doi.org",
    "amazon.com", "alibaba.com", "ebay.com", "play.google.com", "apps.apple.com",
    "techcrunch.com", "forbes.com", "bloomberg.com", "reuters.com", "prnewswire.com",
    "businesswire.com", "globenewswire.com", "newswise.com", "azosensors.com", "qualitymag.com",
    "inspenet.com", "therobotreport.com", "securityweek.com", "crunchbase.com", "pitchbook.com",
    "cbinsights.com", "eu-startups.com", "sifted.eu", "ycombinator.com", "f6s.com",
}


# ---------------------------------------------------------------- yardımcılar
def _atomik_yaz(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def _oku(yol: Path, varsayilan):
    if not yol.exists():
        return varsayilan
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except Exception:
        return varsayilan


def _simdi() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def _alan_adi(url: str) -> str:
    u = url if "://" in url else "https://" + url
    host = urllib.parse.urlparse(u).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def _cvc_skor(cvc_puanlar: dict) -> float:
    toplam = sum(int(cvc_puanlar.get(k, 3)) * w for k, w in CVC_AGIRLIK.items())
    return round(toplam / 5.0, 1)


# ---------------------------------------------------------------- Bağlam Odaklı Arama & Gizlilik Kalkanı
def baglam_gizlilik_temizle(ham_metin: str) -> tuple[str, list[str]]:
    """
    CONSTRAINTS.md Kuralı: İç şirket, tesis ve grup adlarını dış arama motorlarına çıkmadan önce
    yerelde temizler ve hangi iç terimlerin maskelendiğini döndürür.
    """
    metin = (ham_metin or "").strip()
    temizlenenler: list[str] = []
    for kalip in IC_GIZLI_TERIMLER:
        for m in re.finditer(kalip, metin, flags=re.IGNORECASE):
            kelime = m.group(0)
            if kelime.lower() not in [x.lower() for x in temizlenenler]:
                temizlenenler.append(kelime)
        metin = re.sub(kalip, " ", metin, flags=re.IGNORECASE)
    metin = re.sub(r"\s{2,}", " ", metin).strip()
    return metin, temizlenenler


def baglamdan_sorgu_uret(ham_baglam: str, secili_kategori: str = "") -> dict:
    """
    Kullanıcının Türkçe/İngilizce saha ihtiyacını (ör. 'Rafineride yüksek sıcaklık boru hattı için UT ölçüm probu'
    veya 'GES sahalarında termal drone ile hotspot tespiti') analiz eder:
    1) Gizlilik Kalkanı ile iç terimleri maskeler.
    2) İlgili teknik problem kümesini, odak alanını ve saha kısıt ipucunu belirler.
    3) Dış web/haber/akademik API'lere gidecek güvenli İngilizce teknik sorguları üretir.
    """
    temiz_metin, maskelenen = baglam_gizlilik_temizle(ham_baglam)
    kucuk = temiz_metin.lower()

    eslesen_kurallar = []
    for kural in BAGLAM_KURAL_SETI:
        if secili_kategori and kural["kod"] == secili_kategori:
            eslesen_kurallar.append((100, kural))
            continue
        puan = 0
        for tetik in kural["tetikleyiciler"]:
            if re.search(r"\b" + re.escape(tetik), kucuk):
                puan += 3 if len(tetik) >= 4 else 2
            elif tetik in kucuk:
                puan += 1
        if puan > 0:
            eslesen_kurallar.append((puan, kural))

    eslesen_kurallar.sort(key=lambda x: x[0], reverse=True)

    if eslesen_kurallar:
        ana_kural = eslesen_kurallar[0][1]
        sorgular = list(ana_kural["sorgular"])
        # Ek eşleşen kural varsa onun ilk sorgusunu da dahil et
        if len(eslesen_kurallar) > 1 and eslesen_kurallar[1][0] >= 2:
            ek_sorgu = eslesen_kurallar[1][1]["sorgular"][0]
            if ek_sorgu not in sorgular:
                sorgular.append(ek_sorgu)
        kategori_kodu = ana_kural["kod"]
        kategori_baslik = ana_kural["baslik"]
        alan = ana_kural["alan"]
        saha_ipucu = ana_kural["saha_ipucu"]
    else:
        kategori_kodu = "genel_endustriyel"
        kategori_baslik = "Genel Endüstriyel Dijitalleşme & Deep-Tech"
        alan = "endustriyel-ai"
        saha_ipucu = "Saha koşullarına göre ATEX gereksinimi ve On-Prem/OT entegrasyon mimarisi PoC öncesinde doğrulanmalıdır."
        # Kullanıcının temizlenmiş metninden güvenli İngilizce/teknik sorgu oluştur
        temiz_kelimeler = re.findall(r"[a-zA-Z0-9_-]{3,}", temiz_metin)
        baz = " ".join(temiz_kelimeler[:6]) if temiz_kelimeler else "industrial inspection sensor"
        sorgular = [f"{baz} industrial startup technology"]

    # Saha ortamı tespiti (Rafineri / ATEX vs GES / Saha Dışı)
    ortam = "Rafineri / Proses Sahası (ATEX Öncelikli)"
    if any(k in kucuk for k in ("ges", "güneş", "gunes", "solar", "pv", "fotovoltaik", "res", "rüzgar")):
        ortam = "GES / Yenilenebilir Enerji Sahası (ATEX Muaf / Dış Ortam IP65+)"
    elif any(k in kucuk for k in ("scada", "plc", "dcs", "siber", "cyber", "yazılım", "historian", "pi")):
        ortam = "OT / BT Yazılım & Kontrol Ağı (Air-Gapped / On-Prem Öncelikli)"

    return {
        "temiz_baglam": temiz_metin,
        "maskelenen_ic_terimler": maskelenen,
        "gizlilik_kalkani_aktif": True,
        "kategori_kodu": kategori_kodu,
        "kategori_baslik": kategori_baslik,
        "tahmini_alan": alan,
        "saha_ortami": ortam,
        "saha_ipucu": saha_ipucu,
        "dis_sorgular": sorgular[:3],
    }


_ATLAS_KAT_HARITA = {
    "hydrogen": ("hidrojen_elektroliz", "Hidrojen Ekonomisi"),
    "ccus": ("ccus_karbon_yakalama", "Karbon Yakalama & CCUS"),
    "low_carbon_fuels": ("saf_dusuk_karbon_yakit", "SAF / e-Yakıt"),
    "industrial_efficiency": ("endustriyel_verimlilik_ayristirma", "Endüstriyel Verimlilik & Ayrıştırma"),
    "storage_heat": ("enerji_depolama_isi", "Enerji Depolama & Endüstriyel Isı"),
}


def _fmt_usd_kisa(v) -> str:
    try:
        val = float(v)
    except Exception:
        return ""
    if val >= 1e9:
        return f"{val/1e9:.1f} mlr $"
    if val >= 1e6:
        return f"{val/1e6:.1f} mn $"
    if val >= 1e3:
        return f"{round(val/1e3)} bin $"
    return f"{round(val)} $"


def _katalogdan_eslestir(analiz: dict, ham_baglam: str, radar_mod) -> list[dict]:
    """Küratörlü Endüstriyel Deep-Tech Katalogu + Atlas şirketleri içinden bağlama en uygun startup'ları döndürür."""
    kucuk = (analiz.get("temiz_baglam") or ham_baglam or "").lower()
    hedef_kat = analiz.get("kategori_kodu", "")

    radar_db = radar_mod.db_yukle().get("kayitlar", {}) if radar_mod else {}
    radar_domain_map = {_alan_adi(r.get("web") or ""): r for r in radar_db.values()}
    portfoy_list = radar_mod.portfoy_yukle() if (radar_mod and hasattr(radar_mod, "portfoy_yukle")) else []
    havuz_map = havuz_yukle().get("adaylar", {})

    def _durum_bul(ad_v: str, dom_v: str):
        r_kayit = radar_domain_map.get(dom_v)
        pf_kayit = next(
            (p for p in portfoy_list if radar_mod.normalize(p.get("ad", "")) == radar_mod.normalize(ad_v)),
            None,
        ) if radar_mod else None
        h_kayit = havuz_map.get(dom_v)
        durum_etiketi = "Yeni Keşif Adayı"
        mevcut_skor = None
        if r_kayit:
            durum_etiketi = f"Radarda ({r_kayit.get('oneri', 'İnceleniyor')})"
            mevcut_skor = r_kayit.get("skor")
        elif pf_kayit:
            durum_etiketi = f"Portföyde ({pf_kayit.get('asama', 'Kayıtlı')})"
        elif h_kayit and h_kayit.get("durum") == "tamam":
            durum_etiketi = "Aday Havuzunda Hazır"
            mevcut_skor = h_kayit.get("on_skor")
        return r_kayit, pf_kayit, h_kayit, durum_etiketi, mevcut_skor

    sonuclar = []
    gorulen_dom: set[str] = set()
    for aday in ENDUSTRIYEL_STARTUP_KATALOGU:
        skor = 0
        eslesen_etiketler = []
        if aday["kategori"] == hedef_kat:
            skor += 40
        for et in aday.get("etiketler", []):
            if et.lower() in kucuk:
                skor += 18
                eslesen_etiketler.append(et)
        if aday["ad"].lower() in kucuk:
            skor += 50
            eslesen_etiketler.append(aday["ad"])

        if skor <= 0:
            continue

        dom = _alan_adi(aday["web"])
        gorulen_dom.add(dom)
        r_kayit, pf_kayit, h_kayit, durum_etiketi, mevcut_skor = _durum_bul(aday["ad"], dom)

        sonuclar.append({
            "ad": aday["ad"],
            "web": aday["web"],
            "domain": dom,
            "ulke": aday["ulke"],
            "alan": aday["alan"],
            "atex": aday["atex"],
            "trl": aday["trl"],
            "neden_uygun": aday["neden_uygun"],
            "eslesen_etiketler": eslesen_etiketler or [aday["kategori"]],
            "uyum_puani": min(99, 55 + skor // 2),
            "durum_etiketi": durum_etiketi,
            "radarda": bool(r_kayit),
            "portfoyde": bool(pf_kayit),
            "havuzda": bool(h_kayit),
            "mevcut_skor": mevcut_skor,
            "kaynak_tipi": "Endüstriyel Deep-Tech Katalogu",
        })

    # Atlas Dekarbonizasyon Radarı şirketlerini bağlam veya şirket adıyla eşleştir
    if atlas_intel is not None:
        try:
            atlas_d = atlas_intel.load_atlas_data()
            for ac in atlas_d.get("companies", []):
                web_u = (ac.get("website") or "").strip()
                if not web_u:
                    continue
                dom = _alan_adi(web_u)
                if not dom or dom in gorulen_dom:
                    continue
                th = ac.get("theme") or ""
                kat_kod, th_label = _ATLAS_KAT_HARITA.get(th, ("", "Dekarbonizasyon"))
                ad_v = (ac.get("name") or "").strip()
                skor = 0
                eslesen_etiketler = []
                if kat_kod and kat_kod == hedef_kat:
                    skor += 40
                    eslesen_etiketler.append(th_label)
                if ad_v and ad_v.lower() in kucuk:
                    skor += 55
                    eslesen_etiketler.append(ad_v)
                elif th_label.lower() in kucuk or (th and th in kucuk):
                    skor += 24
                    eslesen_etiketler.append(th_label)
                if skor <= 0:
                    continue

                gorulen_dom.add(dom)
                r_kayit, pf_kayit, h_kayit, durum_etiketi, mevcut_skor = _durum_bul(ad_v, dom)
                tur_str = ac.get("latest_round") or "Tur bilgisi"
                amt_str = _fmt_usd_kisa(ac.get("latest_round_usd"))
                dt_str = ac.get("latest_round_date") or ""
                neden = f"Atlas Dekarbonizasyon Radarı ({th_label}) adayı"
                if ac.get("latest_round") or amt_str:
                    neden += f" — Son tur: {tur_str}" + (f" · {amt_str}" if amt_str else "") + (f" ({dt_str})" if dt_str else "")
                if ac.get("description"):
                    neden += f". {str(ac['description'])[:150]}"
                if ac.get("latest_round_usd"):
                    skor += 6

                sonuclar.append({
                    "ad": ad_v,
                    "web": web_u,
                    "domain": dom,
                    "ulke": ac.get("country") or "Teyit edilecek",
                    "alan": "enerji-dekarb",
                    "atex": "Teyit edilmedi",
                    "trl": "TRL 7-9",
                    "neden_uygun": neden,
                    "eslesen_etiketler": eslesen_etiketler or [th_label],
                    "uyum_puani": min(96, 52 + skor // 2),
                    "durum_etiketi": durum_etiketi,
                    "radarda": bool(r_kayit),
                    "portfoyde": bool(pf_kayit),
                    "havuzda": bool(h_kayit),
                    "mevcut_skor": mevcut_skor,
                    "kaynak_tipi": "Atlas Dekarbonizasyon Radarı",
                })
        except Exception:
            pass

    sonuclar.sort(key=lambda x: (not x["radarda"], x["uyum_puani"]), reverse=True)
    return sonuclar[:35]


def _canli_web_sorgula(sorgu: str, ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> list[dict]:
    """
    Verilen güvenli İngilizce teknik sorguyu:
    1) Google News RSS
    2) Bing News RSS (hedef makale URL'sini çıkararak)
    3) OpenAlex Akademik & Spin-Off API
    üzerinden canlı sorgular ve haber/yayın ipuçlarını döndürür.
    """
    ipucu_listesi: list[dict] = []
    opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()

    # 1. Google News RSS
    try:
        g_url = (
            "https://news.google.com/rss/search?q="
            + urllib.parse.quote(sorgu)
            + "&hl=en-US&gl=US&ceid=US:en"
        )
        if url_kontrol_fn is None or url_kontrol_fn(g_url)[0]:
            req = urllib.request.Request(g_url, headers={"User-Agent": ua})
            with opener.open(req, timeout=6) as r:
                kok = ET.fromstring(r.read(600_000))
            for item in kok.findall(".//item")[:6]:
                baslik = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()[:16]
                src_el = item.find("source")
                kaynak_ad = (src_el.text or "Google News").strip() if src_el is not None else "Google News"
                kaynak_url = (src_el.attrib.get("url") or "").strip() if src_el is not None else ""
                aday_dom = _alan_adi(kaynak_url) if kaynak_url else ""
                ipucu_listesi.append({
                    "baslik": baslik,
                    "link": kaynak_url or link,
                    "kaynak": kaynak_ad,
                    "tarih": pub,
                    "aday_domain": aday_dom if (aday_dom and aday_dom not in HARIC_DOMAINLER) else "",
                    "kanal": "Canlı Haber / Sektör Basını",
                })
    except Exception:
        pass

    # 2. Bing News RSS (gerçek hedef URL'yi &url= parametresinden ayıklar)
    try:
        b_url = "https://www.bing.com/news/search?q=" + urllib.parse.quote(sorgu) + "&format=rss"
        if url_kontrol_fn is None or url_kontrol_fn(b_url)[0]:
            req = urllib.request.Request(b_url, headers={"User-Agent": ua})
            with opener.open(req, timeout=6) as r:
                kok2 = ET.fromstring(r.read(600_000))
            for item in kok2.findall(".//item")[:5]:
                baslik = (item.findtext("title") or "").strip()
                ham_link = (item.findtext("link") or "").strip()
                aciklama = re.sub(r"<[^>]+>", " ", item.findtext("description") or "").strip()[:200]
                gercek_url = ham_link
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(ham_link).query)
                if "url" in qs and qs["url"]:
                    gercek_url = qs["url"][0]
                dom = _alan_adi(gercek_url)
                ipucu_listesi.append({
                    "baslik": baslik,
                    "ozet": aciklama,
                    "link": gercek_url,
                    "kaynak": dom or "Bing Industrial News",
                    "tarih": (item.findtext("pubDate") or "")[:16],
                    "aday_domain": dom if (dom and dom not in HARIC_DOMAINLER) else "",
                    "kanal": "Endüstriyel Haber Akışı",
                })
    except Exception:
        pass

    # 3. OpenAlex Akademik & Spin-Off Yayın Arama API
    try:
        oa_url = "https://api.openalex.org/works?search=" + urllib.parse.quote(sorgu) + "&per-page=4"
        if url_kontrol_fn is None or url_kontrol_fn(oa_url)[0]:
            req = urllib.request.Request(oa_url, headers={"User-Agent": ua, "Accept": "application/json"})
            with opener.open(req, timeout=6) as r:
                oa_data = json.loads(r.read(400_000).decode("utf-8", errors="replace"))
            for w in oa_data.get("results", [])[:4]:
                w_title = (w.get("title") or "").strip()
                if not w_title:
                    continue
                yil = w.get("publication_year") or ""
                doi = w.get("doi") or w.get("id") or ""
                kurumlar = []
                for auth in (w.get("authorships") or [])[:3]:
                    for inst in (auth.get("institutions") or []):
                        iname = inst.get("display_name")
                        if iname and iname not in kurumlar:
                            kurumlar.append(iname)
                ipucu_listesi.append({
                    "baslik": w_title,
                    "ozet": f"Ar-Ge / Spin-off Kurumu: {', '.join(kurumlar[:2])}" if kurumlar else "Akademik / Ar-Ge Yayını",
                    "link": doi,
                    "kaynak": f"OpenAlex Ar-Ge ({yil})",
                    "tarih": str(yil),
                    "aday_domain": "",
                    "kanal": "Akademik Spin-Off & Patent Radarı",
                })
    except Exception:
        pass

    return ipucu_listesi


def baglam_ara(
    baglam: str,
    kategori: str,
    otomatik_havuza_ekle: bool,
    ua: str,
    scout_fn,
    radar_mod,
    guvenli_url_fn,
    url_kontrol_fn=None,
    redirect_handler_cls=None,
) -> dict:
    """
    Bağlam odaklı anlık startup keşfi çalıştırır:
    1) Gizlilik Kalkanı ile iç terimleri temizler ve teknik sorguları üretir.
    2) Küratörlü Endüstriyel Katalogdan eşleşen startup adaylarını bulur.
    3) Canlı açık web/haber/akademik kaynaklardan gerçek zamanlı sinyalleri çeker.
    4) İstenirse yeni keşfedilen startup adaylarını otomatik olarak Aday Havuzuna ekleyip canlı taramayı başlatır.
    """
    analiz = baglamdan_sorgu_uret(baglam, kategori)
    adaylar = _katalogdan_eslestir(analiz, baglam, radar_mod)

    canli_ipuclari: list[dict] = []
    gorulen_baslik: set[str] = set()
    for sorgu in analiz["dis_sorgular"][:2]:
        for ipucu in _canli_web_sorgula(sorgu, ua, url_kontrol_fn, redirect_handler_cls):
            b_norm = ipucu["baslik"].lower()[:60]
            if b_norm and b_norm not in gorulen_baslik:
                gorulen_baslik.add(b_norm)
                canli_ipuclari.append(ipucu)

    havuza_eklenenler: list[str] = []
    if otomatik_havuza_ekle and adaylar and scout_fn and guvenli_url_fn:
        yeni_satirlar = [
            f"{a['ad']} | {a['web']}"
            for a in adaylar
            if not a.get("radarda")
        ][:8]
        if yeni_satirlar:
            try:
                res = toplu_baslat("\n".join(yeni_satirlar), scout_fn, radar_mod, guvenli_url_fn)
                havuza_eklenenler = res.get("eklenen", [])
            except Exception:
                pass

    return {
        "tarih": _simdi(),
        "analiz": analiz,
        "adaylar": adaylar,
        "canli_ipuclari": canli_ipuclari[:14],
        "havuza_eklenenler": havuza_eklenenler,
    }


# ---------------------------------------------------------------- Periyodik Otomatik Tarama Motoru
VARSAYILAN_PERIYODIK_AYAR = {
    "aktif": True,
    "aralik_saat": 24,
    "otomatik_havuza_ekle": True,
    "atlas_yenile": True,
    "profiller": [
        {
            "kod": "ut_ndt_korozyon",
            "ad": "UT Ölçüm Probu & Korozyon Sensörleri",
            "baglam": "Yüksek sıcaklık boru hatları ve tanklarda ultrasonik et kalınlığı (UT) ölçüm probu ve korozyon izleme",
            "aktif": True,
        },
        {
            "kod": "ges_solar_yenilenebilir",
            "ad": "GES (Güneş) & Rüzgar Otonom Muayene",
            "baglam": "GES güneş enerji santrallerinde termal drone ile PV panel hotspot ve anomali tespiti",
            "aktif": True,
        },
        {
            "kod": "gaz_kacak_akustik_ogi",
            "ad": "Akustik & Optik Gaz/Buhar Kaçağı (OGI/TDLAS)",
            "baglam": "ATEX sahada akustik kamera ve optik gaz görüntüleme ile metan, hidrojen ve buhar kaçağı tespiti",
            "aktif": True,
        },
        {
            "kod": "atex_robot_drone_kapali_alan",
            "ad": "ATEX Robot & Kapalı Alan Muayene Drone'u",
            "baglam": "ATEX Zone 1 otonom saha robotu ve kapalı alan tank/baca muayene drone'u",
            "aktif": True,
        },
        {
            "kod": "hidrojen_elektroliz",
            "ad": "Hidrojen Ekonomisi & Elektrolizör (PEM/AEM/SOEC)",
            "baglam": "Yeşil hidrojen elektrolizör teknolojileri, RFNBO uyumu ve amonyak taşıma girişimleri",
            "aktif": True,
        },
        {
            "kod": "ccus_karbon_yakalama",
            "ad": "CCUS & Karbon Yakalama (Baca Gazı / DAC)",
            "baglam": "Endüstriyel baca gazı karbon yakalama CCUS, mineralizasyon ve CBAM uyum çözümleri",
            "aktif": True,
        },
        {
            "kod": "saf_dusuk_karbon_yakit",
            "ad": "Düşük Karbonlu Yakıtlar (SAF / e-Yakıt)",
            "baglam": "Sürdürülebilir havacılık yakıtı SAF, AtJ, HEFA ve e-metanol üretim teknolojileri",
            "aktif": True,
        },
        {
            "kod": "enerji_depolama_isi",
            "ad": "Termal Enerji Depolama & Endüstriyel Isı",
            "baglam": "Endüstriyel yüksek sıcaklık termal enerji depolama, ısı bataryası ve LDES çözümleri",
            "aktif": True,
        },
        {
            "kod": "ot_siber_guvenlik",
            "ad": "OT / SCADA Siber Güvenlik",
            "baglam": "Endüstriyel OT ICS SCADA ağlarında pasif varlık envanteri ve anomali tespiti",
            "aktif": False,
        },
    ],
    "son_calisma": "",
    "sonraki_calisma": "",
    "gecmis_calismalar": [],
}


def periyodik_durum_yukle() -> dict:
    with KILIT:
        mevcut = _oku(PERIYODIK_JSON, None)
        if not mevcut or not isinstance(mevcut, dict):
            mevcut = json.loads(json.dumps(VARSAYILAN_PERIYODIK_AYAR))
            _atomik_yaz(PERIYODIK_JSON, mevcut)
        return mevcut


def periyodik_ayar_kaydet(ayar: dict) -> dict:
    with KILIT:
        mevcut = periyodik_durum_yukle()
        if "aktif" in ayar:
            mevcut["aktif"] = bool(ayar["aktif"])
        if "aralik_saat" in ayar:
            mevcut["aralik_saat"] = max(1, min(720, int(ayar["aralik_saat"])))
        if "otomatik_havuza_ekle" in ayar:
            mevcut["otomatik_havuza_ekle"] = bool(ayar["otomatik_havuza_ekle"])
        if "atlas_yenile" in ayar:
            mevcut["atlas_yenile"] = bool(ayar["atlas_yenile"])
        if isinstance(ayar.get("profiller"), list):
            mevcut["profiller"] = ayar["profiller"]

        if mevcut["aktif"]:
            sonraki = dt.datetime.now() + dt.timedelta(hours=mevcut["aralik_saat"])
            mevcut["sonraki_calisma"] = sonraki.isoformat(timespec="seconds")
        else:
            mevcut["sonraki_calisma"] = ""

        _atomik_yaz(PERIYODIK_JSON, mevcut)
        return mevcut


def periyodik_tarama_calistir(
    ua: str,
    scout_fn,
    radar_mod,
    guvenli_url_fn,
    url_kontrol_fn=None,
    redirect_handler_cls=None,
) -> dict:
    """
    Aktif tüm periyodik izleme profillerini sırayla tarar, yeni startup adaylarını
    Aday Havuzuna (`aday_havuzu.json`) ekler, Atlas canlı haber kaynaklarını günceller
    ve çalışma özetini `periyodik_tarama.json` içine kaydeder.
    """
    durum = periyodik_durum_yukle()
    aktif_profiller = [p for p in durum.get("profiller", []) if p.get("aktif")]
    if not aktif_profiller:
        aktif_profiller = durum.get("profiller", [])[:2]

    toplam_aday = 0
    toplam_yeni_havuz = []
    toplam_haber = 0
    profil_ozetleri = []

    for prof in aktif_profiller:
        sonuc = baglam_ara(
            baglam=prof.get("baglam", ""),
            kategori=prof.get("kod", ""),
            otomatik_havuza_ekle=bool(durum.get("otomatik_havuza_ekle", True)),
            ua=ua,
            scout_fn=scout_fn,
            radar_mod=radar_mod,
            guvenli_url_fn=guvenli_url_fn,
            url_kontrol_fn=url_kontrol_fn,
            redirect_handler_cls=redirect_handler_cls,
        )
        eklenen = sonuc.get("havuza_eklenenler", [])
        toplam_aday += len(sonuc.get("adaylar", []))
        toplam_haber += len(sonuc.get("canli_ipuclari", []))
        for e in eklenen:
            if e not in toplam_yeni_havuz:
                toplam_yeni_havuz.append(e)
        profil_ozetleri.append({
            "profil": prof.get("ad", prof.get("kod", "")),
            "aday_sayisi": len(sonuc.get("adaylar", [])),
            "yeni_havuz": len(eklenen),
            "canli_ipucu": len(sonuc.get("canli_ipuclari", [])),
        })

    atlas_yeni = 0
    if durum.get("atlas_yenile", True) and atlas_intel is not None:
        try:
            ar = atlas_intel.refresh_atlas_live(ua=ua, url_kontrol_fn=url_kontrol_fn, redirect_handler_cls=redirect_handler_cls)
            atlas_yeni = int(ar.get("added_news", 0))
        except Exception:
            atlas_yeni = 0

    simdi_dt = dt.datetime.now()
    sonraki_dt = simdi_dt + dt.timedelta(hours=max(1, int(durum.get("aralik_saat", 24))))
    kayit_log = {
        "tarih": simdi_dt.isoformat(timespec="seconds"),
        "taranan_profil_sayisi": len(aktif_profiller),
        "bulunan_aday_sayisi": toplam_aday,
        "havuza_eklenen_yeni": toplam_yeni_havuz,
        "canli_haber_ipucu": toplam_haber,
        "atlas_yeni_haber": atlas_yeni,
        "detaylar": profil_ozetleri,
    }

    with KILIT:
        guncel = periyodik_durum_yukle()
        guncel["son_calisma"] = simdi_dt.isoformat(timespec="seconds")
        guncel["sonraki_calisma"] = sonraki_dt.isoformat(timespec="seconds") if guncel.get("aktif") else ""
        gecmis = list(guncel.get("gecmis_calismalar") or [])
        gecmis.insert(0, kayit_log)
        guncel["gecmis_calismalar"] = gecmis[:20]
        _atomik_yaz(PERIYODIK_JSON, guncel)

    return {"ok": True, "ozet": kayit_log, "periyodik": guncel}


def periyodik_zamanlayici_baslat(
    ua: str,
    scout_fn,
    radar_mod,
    guvenli_url_fn,
    url_kontrol_fn=None,
    redirect_handler_cls=None,
) -> None:
    """Web sunucusu çalışırken arka planda periyodik tarama vaktini kontrol eden daemon iş parçacığı."""
    global _PERIYODIK_THREAD
    if _PERIYODIK_THREAD is not None and _PERIYODIK_THREAD.is_alive():
        return

    def _dongu():
        while True:
            time.sleep(60)
            try:
                d = periyodik_durum_yukle()
                if not d.get("aktif"):
                    continue
                sonraki_s = d.get("sonraki_calisma") or ""
                if not sonraki_s:
                    # İlk kez zamanla
                    periyodik_ayar_kaydet({"aktif": True})
                    continue
                sonraki_dt = dt.datetime.fromisoformat(sonraki_s)
                if dt.datetime.now() >= sonraki_dt:
                    periyodik_tarama_calistir(
                        ua=ua,
                        scout_fn=scout_fn,
                        radar_mod=radar_mod,
                        guvenli_url_fn=guvenli_url_fn,
                        url_kontrol_fn=url_kontrol_fn,
                        redirect_handler_cls=redirect_handler_cls,
                    )
            except Exception:
                continue

    _PERIYODIK_THREAD = threading.Thread(target=_dongu, name="periyodik-kesif-daemon", daemon=True)
    _PERIYODIK_THREAD.start()


# ---------------------------------------------------------------- aday havuzu
def havuz_yukle() -> dict:
    with KILIT:
        return _oku(HAVUZ_JSON, {"adaylar": {}})


def _havuz_guncelle(anahtar: str, deger: dict) -> None:
    with KILIT:
        h = _oku(HAVUZ_JSON, {"adaylar": {}})
        mevcut = h["adaylar"].get(anahtar, {})
        mevcut.update(deger)
        h["adaylar"][anahtar] = mevcut
        _atomik_yaz(HAVUZ_JSON, h)


def havuz_sil(anahtar: str) -> bool:
    with KILIT:
        h = _oku(HAVUZ_JSON, {"adaylar": {}})
        var = anahtar in h["adaylar"]
        h["adaylar"].pop(anahtar, None)
        _atomik_yaz(HAVUZ_JSON, h)
        return var


def havuz_aday(anahtar: str) -> dict | None:
    return havuz_yukle()["adaylar"].get(anahtar)


def url_ayikla(metin: str) -> list[tuple[str, str]]:
    """Serbest metinden (ad, url) çiftleri çıkarır. Satır: 'Ad | url' veya yalnızca 'url'."""
    sonuc, gorulen = [], set()
    for satir in (metin or "").splitlines():
        satir = satir.strip()
        if not satir:
            continue
        ad = ""
        if "|" in satir:
            ad, _, satir = satir.partition("|")
            ad, satir = ad.strip(), satir.strip()
        m = re.search(r"(https?://\S+|(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/\S*)?)", satir, re.I)
        if not m:
            continue
        url = m.group(1).rstrip(".,;)")
        dom = _alan_adi(url)
        if dom and dom not in gorulen:
            gorulen.add(dom)
            sonuc.append((ad, url))
    return sonuc


def _aday_isle(anahtar: str, url: str, ad: str, scout_fn, radar_mod) -> None:
    _havuz_guncelle(anahtar, {"durum": "taraniyor", "baslangic": _simdi()})
    try:
        s = scout_fn(url, ad, "")
        pf = s.get("prefill") or {}
        puanlar = pf.get("puanlar") or s.get("tahmini_puanlar") or {}
        on_skor = radar_mod.skor_hesapla(puanlar) if puanlar else None
        osint_skor = ((s.get("osint") or {}).get("degerlendirme") or {}).get("skor")
        uy = s.get("uzman_yorumu") or {}
        alan_kodu = pf.get("alan") or s.get("tahmini_alan") or "endustriyel-ai"
        benzer_portfoy = list(uy.get("benzer_portfoy") or [])[:2]
        if not benzer_portfoy and hasattr(radar_mod, "portfoy_yukle"):
            benzer_portfoy = [
                p["ad"]
                for p in radar_mod.portfoy_yukle()
                if p.get("alan") == alan_kodu and radar_mod.normalize(p.get("ad", "")) != radar_mod.normalize(s.get("ad") or ad)
            ][:2]
        _havuz_guncelle(anahtar, {
            "durum": "tamam",
            "bitis": _simdi(),
            "ad": s.get("ad") or ad,
            "url": s.get("url") or url,
            "domain": s.get("domain") or anahtar,
            "alan": alan_kodu,
            "ulke": pf.get("ulke", ""),
            "ozet": (pf.get("ozet") or s.get("aciklama") or "")[:300],
            "on_skor": on_skor,
            "on_cvc": _cvc_skor(pf.get("cvc_puanlar") or {}) if pf.get("cvc_puanlar") else None,
            "osint_skor": osint_skor,
            "sinyal_sayisi": s.get("toplam_sinyal", 0),
            "atex": pf.get("atex_iecex", "Teyit edilmedi"),
            "ic_eslesme": [e.get("ad") for e in (s.get("ic_eslesmeler") or [])][:3],
            "benzer_portfoy": benzer_portfoy,
            "uzman_ozet": uy.get("ozet_gorus", ""),
            "uyari": s.get("engellenen_uyari", ""),
            "scout": s,
        })
    except Exception as e:  # noqa: BLE001
        _havuz_guncelle(anahtar, {"durum": "hata", "bitis": _simdi(), "hata": str(e)[:300]})


def toplu_baslat(metin: str, scout_fn, radar_mod, guvenli_url_fn) -> dict:
    ciftler = url_ayikla(metin)
    if not ciftler:
        raise ValueError("Geçerli URL bulunamadı. Her satıra bir adres veya 'Ad | adres' yazın.")
    if len(ciftler) > 25:
        raise ValueError("Tek seferde en fazla 25 adres işlenebilir.")
    eklenen, atlanan = [], []
    for ad, url in ciftler:
        temiz = guvenli_url_fn(url)
        if not temiz:
            atlanan.append({"url": url, "neden": "Geçersiz / izin verilmeyen adres"})
            continue
        anahtar = _alan_adi(temiz)
        mevcut = havuz_aday(anahtar)
        if mevcut and mevcut.get("durum") in ("bekliyor", "taraniyor"):
            atlanan.append({"url": url, "neden": "Zaten sırada"})
            continue
        _havuz_guncelle(anahtar, {
            "durum": "bekliyor", "ad": ad or anahtar.split(".")[0].capitalize(), "url": temiz,
            "domain": anahtar, "eklenme": _simdi(), "hata": "", "kaynak": "toplu",
        })
        _POOL.submit(_aday_isle, anahtar, temiz, ad, scout_fn, radar_mod)
        eklenen.append(anahtar)
    return {"eklenen": eklenen, "atlanan": atlanan}


# ---------------------------------------------------------------- haber akışları
def kaynaklari_yukle() -> dict:
    with KILIT:
        k = _oku(KAYNAK_JSON, None)
        if not k:
            k = json.loads(json.dumps(VARSAYILAN_KAYNAKLAR))
            _atomik_yaz(KAYNAK_JSON, k)
        return k


def kaynaklari_kaydet(veri: dict, url_kontrol_fn=None) -> dict:
    akislar = []
    for a in (veri.get("akislar") or []):
        url = (a.get("url") or "").strip()
        p = urllib.parse.urlparse(url)
        if p.scheme in ("http", "https") and p.netloc:
            if url_kontrol_fn is not None:
                ok, neden = url_kontrol_fn(url)
                if not ok:
                    raise ValueError(f"Güvenlik duvarı RSS adresini reddetti ({url}): {neden}")
            akislar.append({"ad": (a.get("ad") or p.netloc).strip(), "url": url})
    kelimeler = [k.strip().lower() for k in (veri.get("anahtar_kelimeler") or []) if str(k).strip()]
    out = {"akislar": akislar, "anahtar_kelimeler": kelimeler}
    with KILIT:
        _atomik_yaz(KAYNAK_JSON, out)
    return out


def _etiket(e: ET.Element) -> str:
    return e.tag.rsplit("}", 1)[-1].lower()


def _akis_cek(akis: dict, kelimeler: list[str], ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    try:
        if url_kontrol_fn is not None:
            ok, neden = url_kontrol_fn(akis["url"])
            if not ok:
                return {"kaynak": akis["ad"], "ok": False, "hata": neden, "ogeler": []}
        req = urllib.request.Request(akis["url"], headers={"User-Agent": ua, "Accept": "application/rss+xml, application/atom+xml, text/xml, */*"})
        opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
        with opener.open(req, timeout=8) as r:
            ham = r.read(2_500_000)
        kok = ET.fromstring(ham)
    except Exception as e:  # noqa: BLE001
        return {"kaynak": akis["ad"], "ok": False, "hata": str(e)[:120], "ogeler": []}

    ogeler = []
    for item in kok.iter():
        if _etiket(item) not in ("item", "entry"):
            continue
        alan = {_etiket(c): c for c in item}
        baslik = (alan["title"].text or "").strip() if "title" in alan else ""
        ozet_el = alan.get("description")
        if ozet_el is None:
            ozet_el = alan.get("summary")
        if ozet_el is None:
            ozet_el = alan.get("content")
        ozet = re.sub(r"<[^>]+>", " ", (ozet_el.text or "") if ozet_el is not None else "")
        ozet = re.sub(r"\s+", " ", ozet).strip()[:260]
        link = ""
        if "link" in alan:
            link = (alan["link"].text or "").strip() or alan["link"].attrib.get("href", "")
        tarih = ""
        for k in ("pubdate", "published", "updated"):
            if k in alan and alan[k].text:
                tarih = alan[k].text.strip()
                break
        hay = f"{baslik} {ozet}".lower()
        eslesen = [k for k in kelimeler if k in hay]
        if eslesen:
            ogeler.append({"baslik": baslik, "link": link, "tarih": tarih, "ozet": ozet, "eslesen": eslesen[:4], "kaynak": akis["ad"]})
    ogeler.sort(key=lambda o: len(o["eslesen"]), reverse=True)
    return {"kaynak": akis["ad"], "ok": True, "hata": "", "ogeler": ogeler[:12]}


def haberleri_tara(ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    k = kaynaklari_yukle()
    sonuclar = list(
        _POOL_HABER.map(
            lambda a: _akis_cek(a, k["anahtar_kelimeler"], ua, url_kontrol_fn, redirect_handler_cls),
            k["akislar"],
        )
    )
    return {"tarih": _simdi(), "sonuclar": sonuclar}


# ---------------------------------------------------------------- ajan kuyruğu
def kuyruk_yukle() -> dict:
    with KILIT:
        return _oku(KUYRUK_JSON, {"gorevler": []})


def kuyruk_ekle(ad: str, url: str, not_: str, odak: str) -> dict:
    ad = (ad or "").strip()
    if not ad:
        raise ValueError("Şirket adı zorunludur.")
    with KILIT:
        q = _oku(KUYRUK_JSON, {"gorevler": []})
        gorev = {
            "id": f"gorev-{dt.datetime.now().strftime('%Y%m%d%H%M%S%f')[:18]}",
            "ad": ad,
            "url": (url or "").strip(),
            "odak": (odak or "").strip(),
            "not": (not_ or "").strip(),
            "durum": "bekliyor",
            "olusturma": _simdi(),
        }
        q["gorevler"].insert(0, gorev)
        _atomik_yaz(KUYRUK_JSON, q)
    return gorev


def kuyruk_durum_guncelle(gid: str, durum: str) -> bool:
    if durum not in ("bekliyor", "isleniyor", "tamamlandi", "iptal"):
        raise ValueError("Geçersiz durum")
    with KILIT:
        q = _oku(KUYRUK_JSON, {"gorevler": []})
        for g in q["gorevler"]:
            if g["id"] == gid:
                g["durum"] = durum
                _atomik_yaz(KUYRUK_JSON, q)
                return True
    return False
