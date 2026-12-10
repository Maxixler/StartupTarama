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

from katalog_verisi import BAGLAM_KURAL_SETI_GENIS, ENDUSTRIYEL_KATALOG_GENIS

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
        {"ad": "Industrial Cyber", "url": "https://industrialcyber.co/feed/"},
        {"ad": "SecurityWeek", "url": "https://www.securityweek.com/feed/"},
        {"ad": "Inspectioneering (NDT & Integrity)", "url": "https://inspectioneering.com/feed"},
        {"ad": "Automation World", "url": "https://www.automationworld.com/rss.xml"},
        {"ad": "TechCrunch Startups", "url": "https://techcrunch.com/category/startups/feed/"},
        {"ad": "VentureBeat AI", "url": "https://venturebeat.com/category/ai/feed/"},
        {"ad": "IoT Now", "url": "https://www.iot-now.com/feed/"},
        {"ad": "Canary Media", "url": "https://www.canarymedia.com/rss.rss"},
        {"ad": "CleanTechnica", "url": "https://cleantechnica.com/feed/"},
        {"ad": "Power Magazine", "url": "https://www.powermag.com/feed/"},
        {"ad": "Bioenergy International", "url": "https://bioenergyinternational.com/feed/"},
        {"ad": "TechCrunch Climate", "url": "https://techcrunch.com/category/climate/feed/"},
        {"ad": "Energy Storage News", "url": "https://www.energy-storage.news/feed/" },
        {"ad": "pv magazine", "url": "https://www.pv-magazine.com/feed/"},
        {"ad": "Utility Dive", "url": "https://www.utilitydive.com/feeds/news/"},
        {"ad": "ESG Today", "url": "https://www.esgtoday.com/feed/"},
        {"ad": "Fuel Cells Works", "url": "https://fuelcellsworks.com/feed/"},
        {"ad": "Chemical Engineering Online", "url": "https://www.chemengonline.com/feed/"},
        {"ad": "Hydrogen Central", "url": "https://hydrogen-central.com/feed/"},
        {"ad": "Offshore Energy", "url": "https://www.offshore-energy.biz/feed/"},
        {"ad": "Sifted Europe Tech", "url": "https://sifted.eu/feed"},
        {"ad": "Latitude Media", "url": "https://www.latitudemedia.com/feed/"},
        {"ad": "Carbon Brief", "url": "https://www.carbonbrief.org/feed/"},
        {"ad": "Hydrogen Europe", "url": "https://hydrogeneurope.eu/feed/"},
        {"ad": "SAF Investor", "url": "https://www.safinvestor.com/feed/"},
        {"ad": "gasworld", "url": "https://www.gasworld.com/feed/"},
    ],
    "anahtar_kelimeler": [
        "refinery", "petrochemical", "oil and gas", "atex", "iecex", "hazardous", "inspection robot",
        "inspection drone", "confined space", "ot security", "industrial cybersecurity", "ics security",
        "iec 62443", "nis2", "data diode", "predictive maintenance", "electrical signature",
        "industrial iot", "wireless sensor", "lorawan", "wirelesshart", "valve position", "steam trap",
        "loto", "smart padlock", "ndt", "corrosion", "ultrasonic thickness", "heat exchanger",
        "furnace tube", "leak detection", "optical gas imaging", "digital twin", "laser scan",
        "point cloud", "p&id", "edge ai", "industrial ai", "frontline worker", "maintenance copilot",
        "computer vision", "workplace safety", "autonomous robot", "solar inspection", "photovoltaic",
        "wastewater", "zero liquid discharge", "hydrogen", "electrolyzer", "ccus", "carbon capture",
        "saf", "e-fuel", "thermal storage", "heat pump", "cbam", "rfnbo", "membrane", "decarbonization",
    ],
}

# ---------------------------------------------------------------- Bağlam Sözlüğü & Endüstriyel Bilgi Tabanı
# 18 problem kümesi ve 127 doğrulanmış endüstriyel deep-tech startup ortak veri katmanından (`katalog_verisi.py`) yüklenir.
BAGLAM_KURAL_SETI = BAGLAM_KURAL_SETI_GENIS
ENDUSTRIYEL_STARTUP_KATALOGU = ENDUSTRIYEL_KATALOG_GENIS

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
    "robotics_drones": ("atex_robot_drone_kapali_alan", "Robotik & İHA", "robotik-drone"),
    "ndt_integrity": ("ut_ndt_korozyon", "İleri NDT & Korozyon", "ndt-muayene"),
    "iiot_edge_loto": ("iiot_kablosuz_vana_titresim", "IIoT, Edge & LOTO", "iiot-sensor"),
    "ot_cyber": ("ot_siber_guvenlik", "OT Siber Güvenlik", "ot-siber"),
    "industrial_ai_rag": ("kestirimci_bakim_ai_ikiz", "Endüstriyel & Bilgi AI", "endustriyel-ai"),
    "vision_digital_twin": ("dijital_ikiz_3d_pid", "Görüntü AI & 3B İkiz", "dijital-ikiz-3d"),
    "hydrogen": ("hidrojen_elektroliz", "Hidrojen Ekonomisi", "enerji-dekarb"),
    "ccus": ("ccus_karbon_yakalama", "Karbon Yakalama & CCUS", "enerji-dekarb"),
    "low_carbon_fuels": ("saf_dusuk_karbon_yakit", "SAF / e-Yakıt", "enerji-dekarb"),
    "industrial_efficiency": ("endustriyel_verimlilik_ayristirma", "Verimlilik, Su & Membran", "enerji-dekarb"),
    "storage_heat": ("enerji_depolama_isi", "Depolama, Isı & GES", "enerji-dekarb"),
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
    hedef_alan = analiz.get("tahmini_alan", "")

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
            skor += 42
        elif hedef_alan and aday.get("alan") == hedef_alan:
            skor += 14
        for et in aday.get("etiketler", []):
            if et.lower() in kucuk:
                skor += 18
                eslesen_etiketler.append(et)
        if aday["ad"].lower() in kucuk:
            skor += 55
            eslesen_etiketler.append(aday["ad"])
        if aday.get("ulke") and len(kucuk) >= 4 and aday["ulke"].lower() in kucuk:
            skor += 16
            eslesen_etiketler.append(aday["ulke"])
        if aday.get("yatirimcilar"):
            for inv in aday["yatirimcilar"].split(","):
                inv_s = inv.strip()
                if len(inv_s) >= 4 and inv_s.lower() in kucuk:
                    skor += 22
                    eslesen_etiketler.append(inv_s)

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
            "kurulus": aday.get("kurulus"),
            "asama": aday.get("asama", ""),
            "fonlama": aday.get("fonlama", ""),
            "fon_usd": aday.get("fon_usd"),
            "yatirimcilar": aday.get("yatirimcilar", ""),
            "alan": aday["alan"],
            "alt_alan": aday.get("alt_alan", ""),
            "atlas_tema": aday.get("atlas_tema", ""),
            "mimari": aday.get("mimari", ""),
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
            "kaynak_tipi": "Endüstriyel Deep-Tech Kataloğu",
        })

    # Atlas İstihbarat Radarı şirketlerini bağlam veya şirket adıyla eşleştir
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
                kat_kod, th_label, th_alan = _ATLAS_KAT_HARITA.get(th, ("", "Teknoloji İstihbaratı", "enerji-dekarb"))
                ad_v = (ac.get("name") or "").strip()
                skor = 0
                eslesen_etiketler = []
                if kat_kod and kat_kod == hedef_kat:
                    skor += 38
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
                tur_str = ac.get("latest_round") or ac.get("stage") or "Tur bilgisi"
                amt_str = _fmt_usd_kisa(ac.get("total_funding_usd") or ac.get("latest_round_usd"))
                dt_str = ac.get("latest_round_date") or ""
                neden = f"Atlas İstihbarat ({th_label}) adayı"
                if ac.get("latest_round") or amt_str:
                    neden += f" · Son tur: {tur_str}" + (f" · {amt_str}" if amt_str else "") + (f" ({dt_str})" if dt_str else "")
                if ac.get("description"):
                    neden += f". {str(ac['description'])[:170]}"
                if ac.get("latest_round_usd") or ac.get("total_funding_usd"):
                    skor += 6

                sonuclar.append({
                    "ad": ad_v,
                    "web": web_u,
                    "domain": dom,
                    "ulke": ac.get("country") or "Küresel",
                    "kurulus": ac.get("founded"),
                    "asama": ac.get("stage") or ac.get("latest_round") or "",
                    "fonlama": amt_str,
                    "fon_usd": ac.get("total_funding_usd") or ac.get("latest_round_usd"),
                    "yatirimcilar": ac.get("investors") or "",
                    "alan": ac.get("alan") or th_alan,
                    "alt_alan": th_label,
                    "atlas_tema": th,
                    "mimari": ac.get("deployment") or "",
                    "atex": ac.get("atex") or "Teyit edilmedi",
                    "trl": ac.get("trl") or "TRL 7-9",
                    "neden_uygun": neden,
                    "eslesen_etiketler": eslesen_etiketler or [th_label],
                    "uyum_puani": min(96, 52 + skor // 2),
                    "durum_etiketi": durum_etiketi,
                    "radarda": bool(r_kayit),
                    "portfoyde": bool(pf_kayit),
                    "havuzda": bool(h_kayit),
                    "mevcut_skor": mevcut_skor,
                    "kaynak_tipi": "Atlas İstihbarat Radarı",
                })
        except Exception:
            pass

    sonuclar.sort(key=lambda x: (not x["radarda"], x["uyum_puani"]), reverse=True)
    return sonuclar[:40]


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
            "baglam": "Yüksek sıcaklık boru hatları ve tanklarda ultrasonik et kalınlığı (UT) ölçüm probu ve CUI korozyon izleme",
            "aktif": True,
        },
        {
            "kod": "atex_robot_drone_kapali_alan",
            "ad": "ATEX Robot & Kapalı Alan Muayene Drone'u",
            "baglam": "ATEX Zone 1 otonom saha robotu, dolu tank içi dalgıç PAUT ve kapalı alan tank/baca muayene drone'u",
            "aktif": True,
        },
        {
            "kod": "gaz_kacak_akustik_ogi",
            "ad": "Akustik & Optik Gaz/Buhar Kaçağı (OGI/TDLAS)",
            "baglam": "ATEX sahada akustik kamera ve optik gaz görüntüleme ile metan, hidrojen, VOC ve buhar kaçağı tespiti",
            "aktif": True,
        },
        {
            "kod": "iiot_kablosuz_vana_titresim",
            "ad": "Kablosuz Vana Konum, Kondenstop & Enerji Hasatlı IIoT",
            "baglam": "ATEX LoRaWAN kablosuz manuel vana konum sensörü, pilsiz kondenstop ve titreşim izleme",
            "aktif": True,
        },
        {
            "kod": "gomulu_edge_loto_ex",
            "ad": "Dijital LOTO (Akıllı Kilit), ATEX Edge & Özel 5G",
            "baglam": "Endüstriyel dijital LOTO akıllı asma kilit, iş izni saha donanımı ve IEC 62443 OT edge gateway",
            "aktif": True,
        },
        {
            "kod": "ot_siber_guvenlik",
            "ad": "OT / ICS Pasif Siber Güvenlik & Veri Diyodu",
            "baglam": "Endüstriyel OT ICS SCADA ağlarında pasif varlık envanteri, veri diyodu ve Zero-Trust uzaktan erişim",
            "aktif": True,
        },
        {
            "kod": "kestirimci_bakim_ai_ikiz",
            "ad": "Endüstriyel AI, MCC ESA Kestirimci Bakım & Kapalı Çevrim APC",
            "baglam": "MCC pano içi elektriksel imza (ESA) kestirimci bakım ve rafineri kapalı çevrim sinir ağı proses optimizasyonu",
            "aktif": True,
        },
        {
            "kod": "kurumsal_bakim_bilgi_ai",
            "ad": "Bakım Dokümanı RAG, Saha Copilot & On-Prem LLM Güvenliği",
            "baglam": "Mühendislik bakım kılavuzu ve SAP PM iş emri RAG saha teknisyen asistanı ve on-prem LLM güvenlik katmanı",
            "aktif": True,
        },
        {
            "kod": "isg_goruntu_video_ai",
            "ad": "İSG / KKD Kamera Analitiği & Erken Yangın/Flare Görüntü AI",
            "baglam": "Mevcut CCTV kameralar üzerinde on-prem KKD, tehlikeli bölge, ramak kala ve erken duman/flare görüntü işleme",
            "aktif": True,
        },
        {
            "kod": "dijital_ikiz_3d_pid",
            "ad": "3B Lazer Tarama (LiDAR) & Akıllı P&ID Sayısallaştırma",
            "baglam": "Kahverengi saha 3B LiDAR nokta bulutu dijital ikizi ve taranmış PDF P&ID şemalarını DEXPI'ye çeviren AI",
            "aktif": True,
        },
        {
            "kod": "ges_solar_yenilenebilir",
            "ad": "GES (Güneş) & Rüzgar Otonom Muayene",
            "baglam": "GES güneş enerji santrallerinde termal drone ile PV panel hotspot ve anomali tespiti",
            "aktif": True,
        },
        {
            "kod": "hidrojen_elektroliz",
            "ad": "Hidrojen Ekonomisi & Elektrolizör (PEM/AEM/SOEC)",
            "baglam": "Yeşil hidrojen elektrolizör teknolojileri, RFNBO uyumu ve amonyak/off-gas H2 membran geri kazanımı",
            "aktif": True,
        },
        {
            "kod": "ccus_karbon_yakalama",
            "ad": "CCUS & Karbon Yakalama (Baca Gazı / MOF)",
            "baglam": "Endüstriyel baca gazı modüler karbon yakalama CCUS, mineralizasyon ve CBAM uyum çözümleri",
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
            "ad": "Termal Enerji Depolama, Isı Pompası & Su/ZLD",
            "baglam": "Endüstriyel yüksek sıcaklık ısı bataryası, buhar ısı pompası ve atıksu geri kazanım ZLD çözümleri",
            "aktif": True,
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
