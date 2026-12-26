#!/usr/bin/env python3
"""
kesif_orkestrator.py - Token-Efektif Çoklu Alt-Ajan Keşif Orkestratörü.

Mimari (Varsayılan: 0 API Token, Yerel Paralel Alt-Ajanlar):
- Ajan-0 (Ayrıştırıcı & Gizlilik Kalkanı): İç kurum terimlerini maskeler, bölge/pazar
  (Asya, Avrupa, Kuzey Amerika, Türkiye, Orta Doğu), bileşik niyet ("startup vendorları")
  ve spesifik teknik arama çekirdeğini çıkarır.
- Ajan-1 (Kurumsal Hafıza & Bölgesel Katalog): Katalog + Atlas + Aday Havuzu taraması;
  bölge dışı yüksek puanlı adayları ana listeden ayırıp `kuresel_referanslar` olarak sunar.
- Ajan-2 (Bölgesel Canlı Web & Domain Keşfi): Bing Web RSS + DuckDuckGo HTML üzerinden
  gerçek şirket domainlerini bulur; B2B pazar yerleri ve haber/sosyal siteleri eler.
- Ajan-3 (Sektör Basını, Patent & Akademik Spin-Off): Tier-1/Tier-2 Google/Bing News RSS
  ve OpenAlex Ar-Ge API'sini tarar; haber yayıncısı domainini asla aday_domain olarak yazmaz.
- Ajan-4 (Canlı Site Doğrulayıcı & Şeytanın Avukatı): Ajan-2'den gelen yeni şirket
  domainlerini paralel ziyaret eder, teknik alaka ve bölge/ATEX/on-prem sinyali doğrular.
- Ajan-5 (Opsiyonel Google One AI Pro - Gemini Flash-Lite Sentez Ajanı): API anahtarı
  tanımlı ve aktifse yalnızca maskelenmiş prompt + ilk 12 adayın tek satırlık özetini
  (< 1.000 token) göndererek kısa Türkçe sentez ve aday önceliklendirme notu üretir.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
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

try:
    import fincept_intel
except Exception:  # pragma: no cover
    fincept_intel = None  # type: ignore

import kaynak_kalitesi  # noqa: E402
import veritabani  # noqa: E402

# ---------------------------------------------------------------- Bölge / Pazar Tanımları
BOLGE_TANIMLARI: dict[str, dict] = {
    "asya": {
        "etiket": "Asya / APAC Pazarı",
        "tetikleyiciler": [
            "asya", "asia", "apac", "uzak doğu", "uzakdogu", "far east",
            "doğu asya", "güney asya", "güneydoğu asya", "southeast asia",
        ],
        "ulkeler": {
            "Japonya", "Singapur", "Güney Kore", "Tayvan", "Çin",
            "Hindistan", "İsrail", "Avustralya", "Malezya", "Hong Kong",
            "Endonezya", "Tayland", "Vietnam",
        },
        "sorgu_eki": "(Japan OR Singapore OR Korea OR Taiwan OR India OR China)",
        "ulke_harita": {
            "japonya": "Japonya", "japan": "Japonya",
            "güney kore": "Güney Kore", "guney kore": "Güney Kore", "kore": "Güney Kore", "korea": "Güney Kore",
            "singapur": "Singapur", "singapore": "Singapur",
            "tayvan": "Tayvan", "taiwan": "Tayvan",
            "çin": "Çin", "cin": "Çin", "china": "Çin",
            "hindistan": "Hindistan", "india": "Hindistan",
            "israil": "İsrail", "israel": "İsrail",
            "avustralya": "Avustralya", "australia": "Avustralya",
            "malezya": "Malezya", "malaysia": "Malezya",
            "hong kong": "Hong Kong",
        },
        "tld_harita": {
            ".jp": "Japonya", ".sg": "Singapur", ".kr": "Güney Kore",
            ".tw": "Tayvan", ".cn": "Çin", ".in": "Hindistan",
            ".il": "İsrail", ".au": "Avustralya", ".my": "Malezya", ".hk": "Hong Kong",
        },
    },
    "avrupa": {
        "etiket": "Avrupa Pazarı",
        "tetikleyiciler": [
            "avrupa", "europe", "eu", "ab pazarı", "iskandinavya", "nordik", "nordic",
        ],
        "ulkeler": {
            "Almanya", "Birleşik Krallık", "İsviçre", "Hollanda", "Norveç",
            "Fransa", "İsveç", "Finlandiya", "İspanya", "Belçika",
            "Avusturya", "İtalya", "Letonya", "İrlanda", "Danimarka", "Polonya",
        },
        "sorgu_eki": "(Europe OR Germany OR UK OR Switzerland OR Netherlands OR Norway)",
        "ulke_harita": {
            "almanya": "Almanya", "germany": "Almanya",
            "birleşik krallık": "Birleşik Krallık", "ingiltere": "Birleşik Krallık", "uk": "Birleşik Krallık",
            "isviçre": "İsviçre", "isvicre": "İsviçre", "switzerland": "İsviçre",
            "hollanda": "Hollanda", "netherlands": "Hollanda",
            "norveç": "Norveç", "norvec": "Norveç", "norway": "Norveç",
            "fransa": "Fransa", "france": "Fransa",
            "isveç": "İsveç", "isvec": "İsveç", "sweden": "İsveç",
            "finlandiya": "Finlandiya", "finland": "Finlandiya",
            "ispanya": "İspanya", "spain": "İspanya",
            "belçika": "Belçika", "belcika": "Belçika", "belgium": "Belçika",
            "avusturya": "Avusturya", "austria": "Avusturya",
            "italya": "İtalya", "italy": "İtalya",
            "irlanda": "İrlanda", "ireland": "İrlanda",
            "letonya": "Letonya",
        },
        "tld_harita": {
            ".de": "Almanya", ".uk": "Birleşik Krallık", ".ch": "İsviçre",
            ".nl": "Hollanda", ".no": "Norveç", ".fr": "Fransa",
            ".se": "İsveç", ".fi": "Finlandiya", ".es": "İspanya", ".be": "Belçika",
        },
    },
    "kuzey_amerika": {
        "etiket": "Kuzey Amerika Pazarı",
        "tetikleyiciler": ["kuzey amerika", "north america", "amerika pazarı"],
        "ulkeler": {"ABD", "Kanada"},
        "sorgu_eki": "(USA OR \"North America\" OR Canada)",
        "ulke_harita": {
            "abd": "ABD", "usa": "ABD", "amerika": "ABD", "united states": "ABD",
            "kanada": "Kanada", "canada": "Kanada",
        },
        "tld_harita": {".ca": "Kanada"},
    },
    "turkiye": {
        "etiket": "Türkiye Pazarı",
        "tetikleyiciler": ["türkiye", "turkiye", "yerli", "teknokent"],
        "ulkeler": {"Türkiye"},
        "sorgu_eki": "(Turkey OR Türkiye OR technopark)",
        "ulke_harita": {"türkiye": "Türkiye", "turkiye": "Türkiye", "turkey": "Türkiye"},
        "tld_harita": {".tr": "Türkiye"},
    },
    "orta_dogu": {
        "etiket": "Orta Doğu / GCC Pazarı",
        "tetikleyiciler": ["orta doğu", "ortadogu", "middle east", "gcc", "körfez bölgesi"],
        "ulkeler": {"BAE", "Suudi Arabistan", "Katar", "Umman", "Kuveyt"},
        "sorgu_eki": "(\"Middle East\" OR UAE OR \"Saudi Arabia\" OR GCC)",
        "ulke_harita": {
            "bae": "BAE", "uae": "BAE", "dubai": "BAE",
            "suudi": "Suudi Arabistan", "saudi": "Suudi Arabistan",
            "katar": "Katar", "qatar": "Katar",
        },
        "tld_harita": {".ae": "BAE", ".sa": "Suudi Arabistan", ".qa": "Katar"},
    },
}

# B2B pazar yeri / dizin / akademik / haber domainleri (Ajan-2 canlı şirket domain keşfinde elenir)
PAZAR_YERI_HARIC = {
    "alibaba.com", "indiamart.com", "made-in-china.com", "globalsources.com",
    "thomasnet.com", "directindustry.com", "kompass.com", "ec21.com",
    "taiwantrade.com", "tradeindia.com", "exportersindia.com", "dhgate.com",
    "aliexpress.com", "amazon.co.jp", "amazon.in", "rakuten.co.jp",
    "zauba.com", "tofler.in", "zoominfo.com", "dnb.com", "tracxn.com",
    "glassdoor.com", "indeed.com", "naukri.com", "scribd.com", "slideshare.net",
    "researchgate.net", "academia.edu", "patents.google.com", "espacenet.com",
    "facebook.com", "instagram.com", "youtube.com", "linkedin.com", "x.com",
    "twitter.com", "reddit.com", "quora.com", "medium.com", "wikipedia.org",
    "bloomberg.com", "reuters.com", "forbes.com", "techcrunch.com", "prnewswire.com",
    "businesswire.com", "globenewswire.com", "bing.com", "google.com", "duckduckgo.com",
    "yahoo.com", "msn.com", "marketsandmarkets.com", "grandviewresearch.com",
    "mordorintelligence.com", "precedenceresearch.com", "verifiedmarketresearch.com",
}

TEKNIK_CEVIRI_SOZLUGU: list[tuple[list[str], str, list[str]]] = [
    (
        ["ut", "ultrasonik", "ultrasonic", "prob", "probe", "kalınlık", "kalinlik", "thickness"],
        '"ultrasonic testing" probe OR transducer thickness NDT',
        ["ultrasonic", "ut", "probe", "transducer", "thickness", "ndt", "paut", "corrosion"],
    ),
    (
        ["eşanjör", "esanjor", "heat exchanger", "tüp demet", "fouling"],
        '"heat exchanger" tube inspection NDT acoustic OR "eddy current"',
        ["heat exchanger", "tube", "inspection", "ndt", "apr", "fouling", "eddy"],
    ),
    (
        ["gaz kaçağ", "gaz kacag", "ogi", "akustik kamera", "metan", "voc", "tdlas"],
        '"optical gas imaging" OR "acoustic camera" leak detection refinery',
        ["gas", "leak", "ogi", "acoustic", "methane", "voc", "tdlas"],
    ),
    (
        ["drone", "iha", "tank", "kapalı alan", "confined space", "robot"],
        'ATEX inspection robot OR drone confined space tank NDT',
        ["robot", "drone", "atex", "inspection", "tank", "confined", "crawler"],
    ),
    (
        ["ot", "scada", "plc", "dcs", "siber", "cyber", "veri diyodu"],
        'OT ICS SCADA passive cybersecurity refinery "IEC 62443"',
        ["ot", "ics", "scada", "cybersecurity", "passive", "plc", "diode"],
    ),
    (
        ["vana", "valve", "kondenstop", "steam trap", "lorawan", "kablosuz sensör"],
        'ATEX LoRaWAN wireless valve position OR "steam trap" sensor',
        ["valve", "lorawan", "wireless", "steam trap", "sensor", "atex"],
    ),
    (
        ["ges", "güneş", "gunes", "solar", "pv", "fotovoltaik", "hotspot"],
        'solar PV thermal drone inspection hotspot IEC 62446',
        ["solar", "pv", "thermal", "drone", "hotspot", "inspection"],
    ),
    (
        ["su", "atıksu", "atiksu", "zld", "membran", "membrane"],
        'industrial wastewater ZLD anti-fouling membrane refinery',
        ["wastewater", "zld", "membrane", "water", "fouling", "filtration"],
    ),
    (
        ["hidrojen", "hydrogen", "elektroliz", "electrolyzer", "pem", "aem", "soec"],
        'green hydrogen electrolyzer PEM AEM SOEC industrial',
        ["hydrogen", "electrolyzer", "pem", "aem", "soec"],
    ),
    (
        ["ccus", "karbon yakalama", "carbon capture", "baca gazı"],
        'modular industrial carbon capture CCUS flue gas',
        ["carbon capture", "ccus", "flue gas", "sorbent", "co2"],
    ),
    (
        ["saf", "e-yakıt", "e-fuel", "fischer-tropsch", "havacılık yakıtı"],
        'sustainable aviation fuel SAF power-to-liquids catalyst',
        ["saf", "aviation fuel", "ptl", "e-fuel", "catalyst"],
    ),
    (
        ["ısı bataryası", "isi bataryasi", "termal depolama", "heat battery", "ısı pompası"],
        'industrial thermal energy storage heat battery steam heat pump',
        ["thermal", "heat battery", "heat pump", "steam", "storage"],
    ),
]


def _simdi() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def _alan_adi(url: str) -> str:
    u = str(url or "").strip()
    if not u:
        return ""
    if "://" not in u:
        u = "https://" + u
    try:
        host = urllib.parse.urlparse(u).netloc.lower()
    except Exception:
        return ""
    return host[4:] if host.startswith("www.") else host


def _domain_yasakli_mi(dom: str, haric_set: set[str]) -> bool:
    if not dom or "." not in dom:
        return True
    if dom in haric_set or dom in PAZAR_YERI_HARIC:
        return True
    for h in PAZAR_YERI_HARIC:
        if dom.endswith("." + h):
            return True
    if any(dom.endswith(ext) for ext in (".gov", ".gov.uk", ".gov.in", ".gov.sg", ".edu", ".ac.jp", ".ac.kr", ".edu.sg", ".ac.in", ".ac.cn", ".edu.cn")):
        return True
    return False


# ---------------------------------------------------------------- Ajan-0: Ayrıştırıcı & Gizlilik Kalkanı
def prompt_ayristir(ham_baglam: str, secili_kategori: str, ui_arama_modu: str, kesif_mod) -> dict:
    """
    Kullanıcı promptunu 0 token ile ayrıştırır:
    - Gizlilik Kalkanı ile iç terimleri maskeler.
    - Bölge/pazar ve varsa spesifik hedef ülkeyi çıkarır.
    - Bileşik niyet ("startup vendorları") algılar.
    - İngilizce teknik sorgu çekirdeğini ve doğrulama anahtar kelimelerini üretir.
    """
    baz_analiz = kesif_mod.baglamdan_sorgu_uret(ham_baglam, secili_kategori, arama_modu=ui_arama_modu)
    temiz = baz_analiz.get("temiz_baglam") or ""
    kucuk = temiz.lower()

    # 1) Bölge ve spesifik ülke tespiti
    bolge_kodu = "kuresel"
    bolge_etiket = "Küresel"
    hedef_ulkeler: set[str] = set()
    birincil_ulkeler: set[str] = set()
    sorgu_eki = ""
    secili_bolge_def = None

    for b_kod, b_def in BOLGE_TANIMLARI.items():
        bolge_tetik = any(
            bool(re.search(r"(?<![a-z0-9çğıöşü])" + re.escape(t) + r"(?![a-z0-9çğıöşü])", kucuk))
            for t in b_def["tetikleyiciler"]
        )
        bulunan_spesifik = set()
        for uk_kw, uk_ad in b_def["ulke_harita"].items():
            if re.search(r"(?<![a-z0-9çğıöşü])" + re.escape(uk_kw) + r"(?![a-z0-9çğıöşü])", kucuk):
                bulunan_spesifik.add(uk_ad)
        if bolge_tetik or bulunan_spesifik:
            bolge_kodu = b_kod
            bolge_etiket = b_def["etiket"]
            hedef_ulkeler = set(b_def["ulkeler"])
            birincil_ulkeler = bulunan_spesifik
            sorgu_eki = b_def["sorgu_eki"]
            secili_bolge_def = b_def
            if bulunan_spesifik:
                ulke_str = ", ".join(sorted(bulunan_spesifik))
                bolge_etiket = f"{b_def['etiket']} ({ulke_str})"
            break

    # 2) Bileşik niyet / olgunluk çözümleyici
    has_startup = bool(re.search(r"\b(startup\w*|girişim\w*|girisim\w*|spin-?off|seed|series\s*[ab])\b", kucuk))
    has_vendor = bool(re.search(r"\b(vendor\w*|tedarikçi\w*|tedarikci\w*|üretici\w*|uretici\w*|oem|firma\w*|şirket\w*|sirket\w*)\b", kucuk))
    has_poc = bool(re.search(r"\b(poc|pilot|saha\s*deneme)\b", kucuk))

    etkin_mod = ui_arama_modu if ui_arama_modu in ("tumu", "poc", "startup", "vendor") else "tumu"
    etkin_mod_etiket = baz_analiz.get("arama_modu_etiketi") or "Karma Keşif"
    hedef_tipler: list[str] = ["startup", "poc_scaleup", "olgun_vendor"]

    if ui_arama_modu == "tumu":
        if has_startup and has_vendor:
            etkin_mod = "hibrit_startup_vendor"
            etkin_mod_etiket = "Hibrit Keşif (Startup + Vendor / OEM)"
            hedef_tipler = ["startup", "poc_scaleup", "olgun_vendor"]
        elif has_poc and not (has_startup or has_vendor):
            etkin_mod = "poc"
            etkin_mod_etiket = "PoC Arama (Hızlı Saha Pilotu, TRL 7-9)"
            hedef_tipler = ["poc_scaleup", "startup"]
        elif has_vendor and not has_startup:
            etkin_mod = "vendor"
            etkin_mod_etiket = "Vendor Arama (TRL 9 Olgun Tedarikçi & OEM)"
            hedef_tipler = ["olgun_vendor", "poc_scaleup"]
        elif has_startup and not has_vendor:
            etkin_mod = "startup"
            etkin_mod_etiket = "Startup Arama (Erken/Büyüme Deep-Tech & CVC)"
            hedef_tipler = ["startup", "poc_scaleup"]
    elif ui_arama_modu == "poc":
        hedef_tipler = ["poc_scaleup", "startup"]
    elif ui_arama_modu == "startup":
        hedef_tipler = ["startup", "poc_scaleup"]
    elif ui_arama_modu == "vendor":
        hedef_tipler = ["olgun_vendor", "poc_scaleup"]

    # 3) Teknik çekirdek ve doğrulama kelimeleri
    teknik_cekirdek = ""
    dogrulama_kelimeleri: list[str] = []
    for tetikler, en_sorgu, val_words in TEKNIK_CEVIRI_SOZLUGU:
        eslesme = sum(1 for t in tetikler if t in kucuk)
        if eslesme >= 2 or (len(tetikler) >= 1 and tetikler[0] in kucuk and re.search(r"\b" + re.escape(tetikler[0]) + r"\b", kucuk)):
            teknik_cekirdek = en_sorgu
            dogrulama_kelimeleri = val_words
            break
    if not teknik_cekirdek:
        raw_s = (baz_analiz.get("dis_sorgular") or ["industrial inspection sensor"])[0]
        teknik_cekirdek = re.sub(r'-"market size"|-CAGR', "", raw_s).strip()
        dogrulama_kelimeleri = [w.lower() for w in re.findall(r"[a-zA-Z]{3,}", teknik_cekirdek) if w.lower() not in {"and", "the", "for", "with", "startup", "startups", "oem", "enterprise"}][:6]

    # Bölgesel ve hedefe özel dış sorgular
    web_sorgular: list[str] = []
    if bolge_kodu != "kuresel":
        if etkin_mod == "hibrit_startup_vendor":
            web_sorgular.append(f"{teknik_cekirdek} {sorgu_eki} manufacturer OR startup -\"market size\"")
            web_sorgular.append(f"{teknik_cekirdek} {sorgu_eki} company OR supplier -\"market size\"")
        elif etkin_mod == "vendor":
            web_sorgular.append(f"{teknik_cekirdek} {sorgu_eki} OEM OR manufacturer -\"market size\"")
        else:
            web_sorgular.append(f"{teknik_cekirdek} {sorgu_eki} startup OR company -\"market size\"")
    else:
        for sq in (baz_analiz.get("dis_sorgular") or [])[:2]:
            web_sorgular.append(sq)
        if not web_sorgular:
            web_sorgular.append(f'{teknik_cekirdek} -"market size"')

    haber_sorgusu = f"{teknik_cekirdek}" + (f" {sorgu_eki}" if sorgu_eki else "") + ' -"market size" -CAGR'

    baz_analiz["arama_modu"] = ui_arama_modu
    baz_analiz["etkin_arama_modu"] = etkin_mod
    baz_analiz["arama_modu_etiketi"] = etkin_mod_etiket
    baz_analiz["dis_sorgular"] = web_sorgular[:3]

    return {
        "analiz": baz_analiz,
        "bolge_bilgisi": {
            "kod": bolge_kodu,
            "etiket": bolge_etiket,
            "ulkeler": sorted(hedef_ulkeler),
            "birincil_ulkeler": sorted(birincil_ulkeler),
            "sorgu_eki": sorgu_eki,
            "tld_harita": (secili_bolge_def or {}).get("tld_harita", {}),
        },
        "etkin_mod": etkin_mod,
        "hedef_tipler": hedef_tipler,
        "teknik_cekirdek": teknik_cekirdek,
        "dogrulama_kelimeleri": dogrulama_kelimeleri,
        "web_sorgular": web_sorgular[:2],
        "haber_sorgusu": haber_sorgusu,
    }


# ---------------------------------------------------------------- Ajan-1: Kurumsal Hafıza & Bölgesel Katalog
def _ajan1_katalog_tara(plan: dict, ham_baglam: str, kesif_mod, radar_mod) -> tuple[list[dict], list[dict], dict]:
    t0 = time.monotonic()
    analiz = plan["analiz"]
    bolge = plan["bolge_bilgisi"]
    bolge_kodu = bolge["kod"]
    hedef_ulkeler = set(bolge["ulkeler"])
    birincil_ulkeler = set(bolge["birincil_ulkeler"])
    etkin_mod = plan["etkin_mod"]
    temiz_kucuk = (analiz.get("temiz_baglam") or ham_baglam or "").lower()

    # Önce mevcut katalog + Atlas + havuz eşleştiricisini `tumu` modunda çağır (kısıtları kendimiz hibrit uygularız)
    alt_analiz = dict(analiz)
    alt_analiz["arama_modu"] = "tumu" if etkin_mod == "hibrit_startup_vendor" else etkin_mod
    ham_adaylar = kesif_mod._katalogdan_eslestir(alt_analiz, ham_baglam, radar_mod)

    # Eğer promptta çok spesifik teknik kelimeler varsa (ör. UT probu), aynı kategorideki
    # ilgisiz yazılım/RBI şirketlerini geri plana it (ör. Cenosco gibi RBI yazılımları UT prob değildir)
    ut_istegi = bool(re.search(r"\b(ut|ultrasonik|ultrasonic)\b", temiz_kucuk) and re.search(r"\b(prob\w*|probe|transd\w*|kalınlık|kalinlik|thickness)\b", temiz_kucuk))
    bolgesel: list[dict] = []
    disarida: list[dict] = []

    for a in ham_adaylar:
        ad_alt = f"{a.get('ad','')} {a.get('alt_alan','')} {a.get('neden_uygun','')}".lower()
        puan = int(a.get("uyum_puani") or 50)
        if ut_istegi:
            has_ut_hw = any(k in ad_alt for k in ("ut ", "ut-", "ultrason", "transdüser", "transducer", "paut", "tofd", "kalınlık", "prob"))
            if has_ut_hw:
                puan += 14
            else:
                puan -= 18

        ulke = (a.get("ulke") or "").strip()
        bolge_eslesti = bolge_kodu == "kuresel" or (ulke in hedef_ulkeler)
        if ulke in birincil_ulkeler:
            puan += 20
        elif bolge_kodu != "kuresel" and ulke in hedef_ulkeler:
            puan += 16

        if etkin_mod == "hibrit_startup_vendor":
            # Hem startup hem vendor/OEM değerlidir; ikisine de ceza yok!
            if a.get("cozum_tipi") in ("startup", "olgun_vendor", "poc_scaleup"):
                puan += 6

        a = dict(a)
        a["uyum_puani"] = max(15, min(99, puan))
        a["bolge_eslesme"] = bolge_eslesti

        if bolge_kodu != "kuresel":
            if bolge_eslesti:
                bolgesel.append(a)
            else:
                disarida.append(a)
        else:
            bolgesel.append(a)

    # Ek güvenlik: Katalogda doğrudan ülke eşleşmesi olup `_katalogdan_eslestir`'in 40 kesmesinde düşenleri yakala
    if bolge_kodu != "kuresel":
        gorulen = {x["domain"] for x in bolgesel}
        hedef_kat = analiz.get("kategori_kodu")
        for c in kesif_mod.ENDUSTRIYEL_STARTUP_KATALOGU:
            if c.get("ulke") not in hedef_ulkeler:
                continue
            dom = _domain_temiz(c.get("web", ""))
            if not dom or dom in gorulen:
                continue
            cat_match = c.get("kategori") == hedef_kat
            tag_match = any(t.lower() in temiz_kucuk for t in c.get("etiketler", []) if len(t) >= 2)
            if not (cat_match or tag_match):
                continue
            olgun = kesif_mod.aday_olgunluk_sinifla(c)
            puan_e = 74 + (14 if cat_match else 0) + (8 if c.get("ulke") in birincil_ulkeler else 0)
            bolgesel.append({
                "ad": c["ad"], "web": c["web"], "domain": dom, "ulke": c["ulke"],
                "kurulus": c.get("kurulus"), "asama": c.get("asama", ""),
                "fonlama": c.get("fonlama", ""), "fon_usd": c.get("fon_usd"),
                "yatirimcilar": c.get("yatirimcilar", ""), "alan": c["alan"],
                "alt_alan": c.get("alt_alan", ""), "atlas_tema": c.get("atlas_tema", ""),
                "mimari": c.get("mimari", ""), "atex": c["atex"], "trl": c["trl"],
                "cozum_tipi": olgun["cozum_tipi"], "cozum_etiketi": olgun["cozum_etiketi"],
                "uygun_modlar": olgun["uygun_modlar"], "neden_uygun": c["neden_uygun"],
                "eslesen_etiketler": [c["ulke"], c.get("kategori", "")],
                "uyum_puani": min(98, puan_e), "durum_etiketi": "Yeni Keşif Adayı",
                "radarda": False, "portfoyde": False, "havuzda": False,
                "mevcut_skor": None, "poc_fark_notu": "", "bolge_eslesme": True,
                "kaynak_tipi": "Endüstriyel Deep-Tech Kataloğu",
            })

    bolgesel.sort(key=lambda x: x["uyum_puani"], reverse=True)
    disarida.sort(key=lambda x: x["uyum_puani"], reverse=True)
    sure = int((time.monotonic() - t0) * 1000)

    ozet = (
        f"{len(bolgesel)} bölgesel aday eşleşti; {len(disarida[:5])} küresel kıyas referansı ayrıldı."
        if bolge_kodu != "kuresel"
        else f"{len(bolgesel)} katalog & kurumsal hafıza adayı sıralandı."
    )
    log = {
        "kod": "ajan1_katalog",
        "ad": "Ajan-1 · Katalog & Kurumsal Hafıza",
        "gorev": f"{bolge['etiket']} filtreli katalog, Atlas ve portföy çakışma taraması",
        "sorgular": [f"kategori:{analiz.get('kategori_kodu')}", f"bolge:{bolge_kodu}", f"mod:{etkin_mod}"],
        "bulunan": len(bolgesel),
        "sure_ms": sure,
        "token": 0,
        "durum": "tamam",
        "ozet": ozet,
    }
    return bolgesel, disarida[:5], log


def _domain_temiz(url: str) -> str:
    return _alan_adi(url)


# ---------------------------------------------------------------- Ajan-2: Canlı Web & Domain Keşfi
def _ajan2_web_kesif(plan: dict, haric_domainler: set[str], ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> tuple[list[dict], dict]:
    t0 = time.monotonic()
    sorgular = plan["web_sorgular"][:2]
    opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
    adaylar: list[dict] = []
    gorulen: set[str] = set()
    hatalar = 0

    for sq in sorgular:
        # 1) Bing Web Search RSS (gerçek şirket web sonuçları)
        try:
            b_url = "https://www.bing.com/search?q=" + urllib.parse.quote(sq) + "&format=rss"
            if url_kontrol_fn is None or url_kontrol_fn(b_url)[0]:
                req = urllib.request.Request(b_url, headers={"User-Agent": ua})
                with opener.open(req, timeout=5) as r:
                    xml_bytes = r.read(350_000)
                kok = ET.fromstring(xml_bytes)
                for item in kok.findall(".//item")[:10]:
                    link = (item.findtext("link") or "").strip()
                    baslik = (item.findtext("title") or "").strip()
                    ozet = (item.findtext("description") or "").strip()[:220]
                    dom = _alan_adi(link)
                    if _domain_yasakli_mi(dom, haric_domainler) or dom in gorulen:
                        continue
                    gorulen.add(dom)
                    adaylar.append({"domain": dom, "url": f"https://{dom}", "kaynak_baslik": baslik, "kaynak_ozet": ozet, "kanal": "Bing Web RSS"})
        except Exception:
            hatalar += 1

        # 2) DuckDuckGo HTML (yedek canlı keşif)
        if len(adaylar) < 6:
            try:
                d_url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(sq)
                if url_kontrol_fn is None or url_kontrol_fn(d_url)[0]:
                    req = urllib.request.Request(d_url, headers={"User-Agent": ua})
                    with opener.open(req, timeout=5) as r:
                        sayfa = r.read(350_000).decode("utf-8", errors="replace")
                    for m in re.finditer(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', sayfa, re.S):
                        ham_href = html.unescape(m.group(1))
                        qs = urllib.parse.parse_qs(urllib.parse.urlparse(ham_href).query)
                        hedef_u = qs.get("uddg", [ham_href])[0]
                        if not hedef_u.startswith("http"):
                            continue
                        dom = _alan_adi(hedef_u)
                        if _domain_yasakli_mi(dom, haric_domainler) or dom in gorulen:
                            continue
                        gorulen.add(dom)
                        baslik = re.sub(r"<[^>]+>", "", html.unescape(m.group(2))).strip()
                        adaylar.append({"domain": dom, "url": f"https://{dom}", "kaynak_baslik": baslik, "kaynak_ozet": "", "kanal": "DuckDuckGo Web"})
                        if len(adaylar) >= 12:
                            break
            except Exception:
                hatalar += 1

    sure = int((time.monotonic() - t0) * 1000)
    log = {
        "kod": "ajan2_web_kesif",
        "ad": "Ajan-2 · Canlı Web & Domain Keşfi",
        "gorev": "Bing Web RSS ve DuckDuckGo üzerinden gerçek şirket domain keşfi (pazar yeri filtresi aktif)",
        "sorgular": sorgular,
        "bulunan": len(adaylar),
        "sure_ms": sure,
        "token": 0,
        "durum": "tamam" if adaylar or hatalar == 0 else "kisitli",
        "ozet": f"{len(adaylar)} yeni aday şirket domaini yakalandı." if adaylar else "Dış web motorundan yeni domain alınamadı (zaman aşımı veya kısıtlama).",
    }
    return adaylar[:10], log


# ---------------------------------------------------------------- Ajan-3: Sektör Basını & OpenAlex
def _basliktan_sirket_ipucu(baslik: str) -> str:
    b = re.sub(r"\s*[-–|]\s*[^-–|]+$", "", baslik or "").strip()
    m = re.match(r"^([A-Z][A-Za-z0-9&.\-]{2,}(?:\s+[A-Z][A-Za-z0-9&.\-]{2,}){0,2})\s+(?:raises|launches|unveils|announces|develops|wins|partners|secures|debuts|introduces|expands)\b", b)
    return m.group(1).strip() if m else ""


def _ajan3_basin_akademik(plan: dict, kesif_mod, ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> tuple[list[dict], dict]:
    t0 = time.monotonic()
    sorgu = plan["haber_sorgusu"]
    etkin_mod = plan["etkin_mod"]
    mod_oa = "startup" if etkin_mod in ("tumu", "startup", "hibrit_startup_vendor") else "vendor"
    opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
    ipucu_listesi: list[dict] = []
    gorulen_baslik: set[str] = set()

    # 1) Google News RSS (Tier-1/Tier-2 allowlist, yayıncı domaini ASLA aday_domain yapılmaz)
    try:
        g_url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(sorgu) + "&hl=en-US&gl=US&ceid=US:en"
        if url_kontrol_fn is None or url_kontrol_fn(g_url)[0]:
            req = urllib.request.Request(g_url, headers={"User-Agent": ua})
            with opener.open(req, timeout=5) as r:
                kok = ET.fromstring(r.read(500_000))
            for item in kok.findall(".//item")[:10]:
                baslik = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()[:16]
                src_el = item.find("source")
                kaynak_ad = (src_el.text or "Google News").strip() if src_el is not None else "Google News"
                kaynak_url = (src_el.attrib.get("url") or "").strip() if src_el is not None else ""
                kalite = kaynak_kalitesi.haber_kaynagi_degerlendir(kaynak_ad, kaynak_url or link, baslik, strict_allowlist=True)
                if not kalite["gecerli"]:
                    continue
                b_norm = baslik.lower()[:60]
                if b_norm in gorulen_baslik:
                    continue
                gorulen_baslik.add(b_norm)
                ipucu_listesi.append({
                    "baslik": baslik,
                    "link": kaynak_url or link,
                    "kaynak": kalite["yayinci"],
                    "kaynak_tier": kalite["etiket"],
                    "tarih": pub,
                    "aday_domain": "",
                    "aday_ipucu": _basliktan_sirket_ipucu(baslik),
                    "kanal": "Tier-1/2 Sektör Basını",
                })
    except Exception:
        pass

    # 2) Bing News RSS
    try:
        b_url = "https://www.bing.com/news/search?q=" + urllib.parse.quote(sorgu) + "&format=rss"
        if url_kontrol_fn is None or url_kontrol_fn(b_url)[0]:
            req = urllib.request.Request(b_url, headers={"User-Agent": ua})
            with opener.open(req, timeout=5) as r:
                kok2 = ET.fromstring(r.read(500_000))
            for item in kok2.findall(".//item")[:8]:
                baslik = (item.findtext("title") or "").strip()
                ham_link = (item.findtext("link") or "").strip()
                aciklama = re.sub(r"<[^>]+>", " ", item.findtext("description") or "").strip()[:200]
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(ham_link).query)
                gercek_url = qs.get("url", [ham_link])[0]
                dom = _alan_adi(gercek_url)
                kalite = kaynak_kalitesi.haber_kaynagi_degerlendir(dom, gercek_url, baslik, strict_allowlist=True)
                if not kalite["gecerli"]:
                    continue
                b_norm = baslik.lower()[:60]
                if b_norm in gorulen_baslik:
                    continue
                gorulen_baslik.add(b_norm)
                ipucu_listesi.append({
                    "baslik": baslik,
                    "ozet": aciklama,
                    "link": gercek_url,
                    "kaynak": kalite["yayinci"],
                    "kaynak_tier": kalite["etiket"],
                    "tarih": (item.findtext("pubDate") or "")[:16],
                    "aday_domain": "",
                    "aday_ipucu": _basliktan_sirket_ipucu(baslik),
                    "kanal": "Endüstriyel Haber Akışı",
                })
    except Exception:
        pass

    # 3) OpenAlex Akademik & Spin-Off API
    if mod_oa == "startup":
        try:
            oa_url = "https://api.openalex.org/works?search=" + urllib.parse.quote(plan["teknik_cekirdek"]) + "&per-page=5"
            if url_kontrol_fn is None or url_kontrol_fn(oa_url)[0]:
                req = urllib.request.Request(oa_url, headers={"User-Agent": ua, "Accept": "application/json"})
                with opener.open(req, timeout=5) as r:
                    oa_data = json.loads(r.read(300_000).decode("utf-8", errors="replace"))
                for w in oa_data.get("results", [])[:5]:
                    w_title = (w.get("title") or "").strip()
                    if not w_title or not kaynak_kalitesi.akademik_yayin_uygun_mu(w_title):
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
                        "ozet": f"Ar-Ge Kurumu: {', '.join(kurumlar[:2])}" if kurumlar else "Akademik Spin-Off / Ar-Ge Yayını",
                        "link": doi,
                        "kaynak": f"OpenAlex ({yil})",
                        "kaynak_tier": "Akademik Spin-Off",
                        "tarih": str(yil),
                        "aday_domain": "",
                        "aday_ipucu": kurumlar[0] if kurumlar else "",
                        "kanal": "Akademik Spin-Off Radarı",
                    })
        except Exception:
            pass

    sure = int((time.monotonic() - t0) * 1000)
    log = {
        "kod": "ajan3_basin_akademik",
        "ad": "Ajan-3 · Sektör Basını & Spin-Off",
        "gorev": "Tier-1/2 onaylı haber akışı + OpenAlex akademik spin-off taraması (yayıncı domain temiz)",
        "sorgular": [sorgu],
        "bulunan": len(ipucu_listesi),
        "sure_ms": sure,
        "token": 0,
        "durum": "tamam",
        "ozet": f"{len(ipucu_listesi)} doğrulanmış basın / akademik spin-off sinyali bulundu.",
    }
    return ipucu_listesi[:14], log


# ---------------------------------------------------------------- Ajan-4: Canlı Site Doğrulayıcı
def _ulke_tahmin(dom: str, metin: str, bolge_bilgisi: dict) -> str:
    tld_harita = bolge_bilgisi.get("tld_harita") or {}
    for ext, ulke in tld_harita.items():
        if dom.endswith(ext):
            return ulke
    m_low = metin.lower()
    for b_def in BOLGE_TANIMLARI.values():
        for kw, ulke in b_def["ulke_harita"].items():
            if len(kw) >= 4 and re.search(r"\b" + re.escape(kw) + r"\b", m_low):
                return ulke
    if bolge_bilgisi.get("kod") != "kuresel":
        return bolge_bilgisi.get("etiket", "Bölgesel")
    return "Doğrulanacak"


def _tek_site_dogrula(aday: dict, plan: dict, ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict | None:
    dom = aday["domain"]
    url = aday["url"]
    if url_kontrol_fn is not None:
        ok, _ = url_kontrol_fn(url)
        if not ok:
            return None
    opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "en,tr;q=0.8"})
        with opener.open(req, timeout=4.5) as r:
            raw = r.read(120_000).decode("utf-8", errors="replace")
    except Exception:
        return None

    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.I | re.S)
    title = html.unescape(re.sub(r"\s+", " ", title_m.group(1))).strip() if title_m else ""
    desc_m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)', raw, re.I)
    desc = html.unescape(desc_m.group(1)).strip() if desc_m else ""
    temiz_metin = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", raw, flags=re.I | re.S)
    temiz_metin = re.sub(r"\s+", " ", html.unescape(temiz_metin))[:6000]
    arama_metni = f"{title} {desc} {temiz_metin}".lower()

    # Park edilmiş / kırık site kontrolü
    if any(p in arama_metni for p in ("domain is for sale", "buy this domain", "parked free", "godaddy")):
        return None

    # Teknik alaka doğrulaması (en az 2 hedef kelime eşleşmeli)
    val_words = plan.get("dogrulama_kelimeleri") or []
    eslesen_kw = [w for w in val_words if w in arama_metni]
    if len(eslesen_kw) < min(2, len(val_words)):
        return None

    # Sinyal taraması
    atex = "ATEX / IECEx sinyali var" if ("atex" in arama_metni or "iecex" in arama_metni) else "Teyit edilmedi"
    mimari = "On-Prem / Lokal" if ("on-prem" in arama_metni or "air-gap" in arama_metni) else "Canlı site incelemesi önerilir"
    ulke = _ulke_tahmin(dom, f"{title} {desc} {temiz_metin[:1500]}", plan["bolge_bilgisi"])
    ad_temiz = re.split(r"\s*[|\-–:]\s*", title)[0].strip() if title else dom.split(".")[0].capitalize()
    ad_temiz = ad_temiz[:55] if ad_temiz else dom

    uyum = min(91, 66 + len(eslesen_kw) * 4 + (5 if atex != "Teyit edilmedi" else 0))
    return {
        "ad": ad_temiz,
        "web": url,
        "domain": dom,
        "ulke": ulke,
        "kurulus": None,
        "asama": "Canlı Web Adayı",
        "fonlama": "",
        "fon_usd": None,
        "yatirimcilar": "",
        "alan": plan["analiz"].get("tahmini_alan") or "ndt-muayene",
        "alt_alan": ", ".join(eslesen_kw[:4]).upper(),
        "atlas_tema": "",
        "mimari": mimari,
        "atex": atex,
        "trl": "Teyit edilecek",
        "cozum_tipi": "startup",
        "cozum_etiketi": "Canlı Keşif (Yeni)",
        "uygun_modlar": ["startup", "poc", "vendor"],
        "neden_uygun": (desc or aday.get("kaynak_ozet") or title or f"{dom} canlı web doğrulamasından geçti.")[:200],
        "dogrulama_notu": f"Ajan-4 doğruladı: {len(eslesen_kw)} teknik eşleşme ({', '.join(eslesen_kw[:4])}). İlk görüşmede ATEX/referans/fiyat teyit edilmelidir.",
        "eslesen_etiketler": eslesen_kw[:4],
        "uyum_puani": uyum,
        "durum_etiketi": "Canlı Webden Yeni Bulundu",
        "radarda": False,
        "portfoyde": False,
        "havuzda": False,
        "mevcut_skor": None,
        "poc_fark_notu": "",
        "bolge_eslesme": True,
        "kaynak_tipi": "Canlı Web Alt-Ajan Keşfi (Doğrulandı)",
    }


def _ajan4_site_dogrula(web_adaylar: list[dict], plan: dict, ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> tuple[list[dict], dict]:
    t0 = time.monotonic()
    hedefler = web_adaylar[:5]
    dogrulananlar: list[dict] = []
    if hedefler:
        with ThreadPoolExecutor(max_workers=4, thread_name_prefix="ajan4") as ex:
            futures = [ex.submit(_tek_site_dogrula, a, plan, ua, url_kontrol_fn, redirect_handler_cls) for a in hedefler]
            for f in futures:
                try:
                    res = f.result(timeout=6)
                    if res:
                        dogrulananlar.append(res)
                except Exception:
                    continue
    sure = int((time.monotonic() - t0) * 1000)
    log = {
        "kod": "ajan4_dogrulayici",
        "ad": "Ajan-4 · Site Doğrulayıcı & Şeytanın Avukatı",
        "gorev": "Yeni domainleri canlı ziyaret edip teknik eşleşme ve sahte/park site kontrolü",
        "sorgular": [h["domain"] for h in hedefler],
        "bulunan": len(dogrulananlar),
        "sure_ms": sure,
        "token": 0,
        "durum": "tamam",
        "ozet": f"{len(hedefler)} aday site denetlendi; {len(dogrulananlar)} şirket canlı doğrulandı.",
    }
    return dogrulananlar, log


# ---------------------------------------------------------------- Ajan-5: Opsiyonel Gemini Flash-Lite Sentez
def _ajan5_gemini_sentez(plan: dict, adaylar: list[dict], zorla_aktif: bool = False) -> tuple[dict | None, dict]:
    t0 = time.monotonic()
    ayarlar = veritabani.ayarlar_oku()
    api_key = str(ayarlar.get("gemini_api_key") or "").strip()
    aktif = bool(ayarlar.get("gemini_aktif", False)) or zorla_aktif
    model = str(ayarlar.get("gemini_model") or "gemini-2.5-flash-lite").strip()

    if not aktif or not api_key or not adaylar:
        return None, {
            "kod": "ajan5_gemini_sentez",
            "ad": "Ajan-5 · Gemini Flash-Lite Sentez (Opsiyonel)",
            "gorev": "Google One AI Pro API kredisiyle düşük token (<1K) kısa liste sentezi",
            "sorgular": [],
            "bulunan": 0,
            "sure_ms": int((time.monotonic() - t0) * 1000),
            "token": 0,
            "durum": "atlandi",
            "ozet": "0 Token Modu: Gemini API anahtarı kapalı; yerel 4 alt-ajan çıktısı kullanıldı.",
        }

    # Yalnızca gizlilik maskesinden geçmiş bağlam + ilk 12 adayın tek satırlık özeti
    kisa_liste = [
        f"{a['ad']}|{a.get('ulke','')}|{a.get('cozum_etiketi','')}|{a.get('atex','')}|{a.get('uyum_puani',0)}"
        for a in adaylar[:12]
    ]
    istem = (
        "Endüstriyel teknoloji keşif analisti olarak yanıtla. Yalnızca JSON döndür: "
        '{"ozet":"2 cümlelik Türkçe sentez","oncelik_notu":"En güçlü 3 adayın tek satır özeti"}.\n'
        f"İhtiyaç: {plan['analiz'].get('temiz_baglam','')[:240]}\n"
        f"Bölge: {plan['bolge_bilgisi']['etiket']} | Mod: {plan['analiz'].get('arama_modu_etiketi','')}\n"
        "Adaylar (Ad|Ülke|Tip|ATEX|Uyum):\n" + "\n".join(kisa_liste)
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    govde = {
        "contents": [{"parts": [{"text": istem}]}],
        "generationConfig": {"maxOutputTokens": 350, "temperature": 0.2, "responseMimeType": "application/json"},
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(govde).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read(100_000).decode("utf-8", errors="replace"))
        token_say = int(((data.get("usageMetadata") or {}).get("totalTokenCount")) or 0)
        ham_txt = ((((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [{}])[0].get("text")) or "{}"
        parsed = json.loads(ham_txt)
        sure = int((time.monotonic() - t0) * 1000)
        sentez = {
            "model": model,
            "ozet": str(parsed.get("ozet") or "").strip(),
            "oncelik_notu": str(parsed.get("oncelik_notu") or "").strip(),
            "token": token_say,
        }
        return sentez, {
            "kod": "ajan5_gemini_sentez",
            "ad": f"Ajan-5 · {model} Sentez",
            "gorev": "Maskelenmiş aday özetinden düşük tokenlı yönetici sentezi",
            "sorgular": [model],
            "bulunan": 1,
            "sure_ms": sure,
            "token": token_say,
            "durum": "tamam",
            "ozet": f"Sentez üretildi ({token_say} token).",
        }
    except Exception as e:
        return None, {
            "kod": "ajan5_gemini_sentez",
            "ad": f"Ajan-5 · {model} Sentez",
            "gorev": "Google AI Pro hibrit sentez",
            "sorgular": [model],
            "bulunan": 0,
            "sure_ms": int((time.monotonic() - t0) * 1000),
            "token": 0,
            "durum": "hata",
            "ozet": f"Yerel moda geri dönüldü ({str(e)[:80]}).",
        }


# ---------------------------------------------------------------- Ana Orkestratör
def coklu_ajan_baglam_ara(
    baglam: str,
    kategori: str,
    otomatik_havuza_ekle: bool,
    ua: str,
    scout_fn,
    radar_mod,
    guvenli_url_fn,
    kesif_mod,
    url_kontrol_fn=None,
    redirect_handler_cls=None,
    arama_modu: str = "tumu",
    kaydet_oturum: bool = True,
    ai_sentez_kullan: bool = False,
) -> dict:
    t_basla = time.monotonic()
    plan = prompt_ayristir(baglam, kategori, arama_modu, kesif_mod)
    analiz = plan["analiz"]

    # Ajan-1, Ajan-2 ve Ajan-3 paralel çalışır
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="ork") as ex:
        f1 = ex.submit(_ajan1_katalog_tara, plan, baglam, kesif_mod, radar_mod)
        f3 = ex.submit(_ajan3_basin_akademik, plan, kesif_mod, ua, url_kontrol_fn, redirect_handler_cls)
        # Önce Ajan-1 sonucunu beklemeden Ajan-2'yi başlat (genel hariç listesiyle); bitince Ajan-1 domainlerini de ele
        f2 = ex.submit(_ajan2_web_kesif, plan, set(kesif_mod.HARIC_DOMAINLER), ua, url_kontrol_fn, redirect_handler_cls)

        katalog_adaylar, kuresel_ref, log1 = f1.result(timeout=12)
        mevcut_dom = {a["domain"] for a in katalog_adaylar} | {a["domain"] for a in kuresel_ref}
        try:
            web_adaylar_ham, log2 = f2.result(timeout=12)
        except Exception:
            web_adaylar_ham, log2 = [], {
                "kod": "ajan2_web_kesif", "ad": "Ajan-2 · Canlı Web & Domain Keşfi",
                "gorev": "Canlı web araması", "sorgular": plan["web_sorgular"],
                "bulunan": 0, "sure_ms": 0, "token": 0, "durum": "kisitli",
                "ozet": "Canlı web araması zaman aşımına uğradı; katalog ve basın sonuçlarıyla devam edildi.",
            }
        try:
            canli_ipuclari, log3 = f3.result(timeout=12)
        except Exception:
            canli_ipuclari, log3 = [], {
                "kod": "ajan3_basin_akademik", "ad": "Ajan-3 · Sektör Basını & Spin-Off",
                "gorev": "Basın ve OpenAlex", "sorgular": [plan["haber_sorgusu"]],
                "bulunan": 0, "sure_ms": 0, "token": 0, "durum": "kisitli",
                "ozet": "Haber/akademik akış zaman aşımına uğradı.",
            }

    # Ajan-4: Ajan-2'den gelen yeni (katalogda olmayan) domainleri canlı doğrula
    yeni_web_hedefler = [w for w in web_adaylar_ham if w["domain"] not in mevcut_dom]
    dogrulanan_web, log4 = _ajan4_site_dogrula(yeni_web_hedefler, plan, ua, url_kontrol_fn, redirect_handler_cls)

    birlesik_adaylar = list(katalog_adaylar)
    gorulen = {a["domain"] for a in birlesik_adaylar}
    for dw in dogrulanan_web:
        if dw["domain"] not in gorulen:
            gorulen.add(dw["domain"])
            birlesik_adaylar.append(dw)

    birlesik_adaylar.sort(key=lambda x: int(x.get("uyum_puani") or 0), reverse=True)

    # Ajan-5 (Opsiyonel Gemini Flash-Lite)
    ai_sentez, log5 = _ajan5_gemini_sentez(plan, birlesik_adaylar, zorla_aktif=ai_sentez_kullan)

    havuza_eklenenler: list[str] = []
    if otomatik_havuza_ekle and birlesik_adaylar and scout_fn and guvenli_url_fn:
        yeni_satirlar = [
            f"{a['ad']} | {a['web']}"
            for a in birlesik_adaylar
            if not a.get("radarda")
        ][:8]
        if yeni_satirlar:
            try:
                res = kesif_mod.toplu_baslat("\n".join(yeni_satirlar), scout_fn, radar_mod, guvenli_url_fn)
                havuza_eklenenler = res.get("eklenen", [])
            except Exception:
                pass

    alt_ajanlar = [log1, log2, log3, log4, log5]
    toplam_token = sum(int(x.get("token") or 0) for x in alt_ajanlar)
    toplam_sure = int((time.monotonic() - t_basla) * 1000)

    sonuc = {
        "tarih": _simdi(),
        "ham_baglam": (baglam or "").strip(),
        "analiz": analiz,
        "bolge_bilgisi": {
            "kod": plan["bolge_bilgisi"]["kod"],
            "etiket": plan["bolge_bilgisi"]["etiket"],
            "ulkeler": plan["bolge_bilgisi"]["ulkeler"],
            "birincil_ulkeler": plan["bolge_bilgisi"]["birincil_ulkeler"],
        },
        "alt_ajanlar": alt_ajanlar,
        "ai_sentez": ai_sentez,
        "token_kullanimi": toplam_token,
        "sure_ms": toplam_sure,
        "adaylar": birlesik_adaylar[:40],
        "kuresel_referanslar": kuresel_ref,
        "canli_ipuclari": canli_ipuclari[:14],
        "havuza_eklenenler": havuza_eklenenler,
    }

    if kaydet_oturum:
        try:
            veritabani.oturum_kaydet(sonuc, ham_baglam=baglam)
        except Exception:
            pass

    return sonuc
