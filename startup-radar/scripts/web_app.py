#!/usr/bin/env python3
"""
web_app.py - Tüpraş Startup Radar Kişisel Komuta Merkezi Yerel Web Sunucusu.

Sıfır dış bağımlılık (yalnızca Python standart kütüphanesi + ThreadingHTTPServer).
Yerel veritabanlarını (radar.json, portfoy.csv, kisisel_takip.json, osint/*.json)
tek arayüzde birleştirir ve canlı web araştırmasını (Auto-Scout + Flowsint OSINT +
Fincept Dual-Lens CVC/PoC) tarayıcıdan yönetmeyi sağlar.

Kullanım:
  python scripts/web_app.py --port 8080
  python scripts/web_app.py --port 8080 --no-open
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import html.parser
import io
import ipaddress
import json
import os
import re
import secrets
import socket
import sys
import threading
import traceback
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SCRIPTS_DIR = Path(__file__).resolve().parent
KOK = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import atlas_intel  # noqa: E402
import fincept_intel  # noqa: E402
import kesif  # noqa: E402
import osint_enrich  # noqa: E402
import radar  # noqa: E402
import veritabani  # noqa: E402

try:
    import katalog_verisi  # noqa: E402
except Exception:
    katalog_verisi = None

WEB_DIR = KOK / "web"
TAKIP_JSON = KOK / "data" / "kisisel_takip.json"
SESSION_TOKEN = secrets.token_hex(16)
KARAR_DURUMLARI = ("Aday", "İnceleniyor", "Kısa Liste", "Görüşme Önerildi", "Elendi")
OSINT_DIR = KOK / "data" / "osint"
GELEN_DIR = KOK / "data" / "gelen"
STORAGE_LOCK = threading.RLock()
_SCOUT_POOL = ThreadPoolExecutor(max_workers=5, thread_name_prefix="scout")

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/129.0.0.0 Safari/537.36"
)

PORTFOY_KOLONLAR = ["ad", "diger_adlar", "alan", "asama", "ozet"]

# Tuzak/Gizlilik kuralı: Bu terimler ASLA dış HTTP isteğine veya arama sorgusuna konulmaz.
SANAYI_SINYAL_KALIPLARI = {
    "sertifika_saha": [
        r"\batex\b",
        r"\biecex\b",
        r"\bzone\s*[012]\b",
        r"\bclass\s*i\s*div\s*[12]\b",
        r"\bip6[5678]\b",
        r"\bex-?proof\b",
        r"\bhazardous\s+area",
    ],
    "mimari_ot": [
        r"\bon-?prem(?:ise|ises)?\b",
        r"\bair-?gap(?:ped)?\b",
        r"\bedge\s+(?:ai|compute|processing|deployment)\b",
        r"\bopc\s*ua\b",
        r"\bwirelesshart\b",
        r"\blorawan\b",
        r"\bmodbus\b",
        r"\bsap\b",
        r"\bpi\s+system\b|\baveva\b|\bosisoft\b",
        r"\bsiemens\b|\bhoneywell\b|\byokogawa\b",
    ],
    "guvenlik": [
        r"\biso\s*27001\b",
        r"\bsoc\s*2\b",
        r"\biec\s*62443\b",
        r"\bzero\s*trust\b",
        r"\bnist\b",
        r"\bgdpr\b",
    ],
    "rafineri_musteri": [
        r"\brefiner(?:y|ies|ing)\b",
        r"\bpetrochemical\b",
        r"\boil\s*(?:&|and)\s*gas\b",
        r"\bdownstream\b",
        r"\bshell\b",
        r"\baramco\b",
        r"\bequinor\b",
        r"\bbp\b",
        r"\badnoc\b",
        r"\btotalenergies\b",
        r"\bexxon\b",
        r"\bchevron\b",
        r"\bbasf\b",
        r"\bdow\b",
        r"\bsocar\b",
        r"\bpemex\b",
        r"\bpetronas\b",
    ],
    "yatirim_ip": [
        r"\bpre-?seed\b",
        r"\bseed\b",
        r"\bseries\s*[abcde]\b",
        r"\bpatent(?:ed|s)?\b",
        r"\bspin-?off\b",
        r"\braas\b|\bsubscription\b|\blicensing\b",
    ],
}

# Tüpraş Ventures (CVC Yatırım) merceğinde taranacak yatırım, sendikasyon, IP moat ve çıkış sinyalleri
VENTURES_SINYAL_KALIPLARI = {
    "fonlama_tur": [
        r"\bpre-?seed\b",
        r"\bseed\b",
        r"\bseries\s*[abcde]\b",
        r"\bgrowth\s+equity\b",
        r"\braised\b",
        r"\bfunding\b",
        r"\bbacked\s+by\b",
        r"\bvaluation\b",
        r"\boversubscribed\b",
        r"\beic\s+accelerator\b|\bdoe\s+grant\b|\barpa-e\b|\bgrant\b",
    ],
    "sendikasyon_cvc": [
        r"\bemerald\b",
        r"\baramco\b",
        r"\bshell\s+ventures\b",
        r"\bbp\s+ventures\b",
        r"\bchevron\b",
        r"\bequinor\b",
        r"\btotalenergies\b",
        r"\bsiemens\b|\bnext47\b|\bschneider\b",
        r"\bhoneywell\b|\babb\b|\bslb\b|\byokogawa\b",
        r"\bbreakthrough\s+energy\b|\bogci\b|\bhy24\b|\benergy\s+impact\b",
    ],
    "ip_moat": [
        r"\bpatent(?:ed|s)?\b",
        r"\bproprietary\b",
        r"\bspin-?off\b|\bspinoff\b",
        r"\beth\s+zurich\b|\bmit\b|\bstanford\b|\bepfl\b|\bimperial\b|\bfraunhofer\b",
        r"\btrade\s*secret\b|\btrademark\b",
        r"\bbreakthrough\b|\bfirst-of-a-kind\b|\bfoak\b",
    ],
    "is_modeli_arr": [
        r"\barr\b|\brecurring\s+revenue\b",
        r"\bsaas\b|\braas\b|\bsubscription\b",
        r"\benterprise\s+contract\b|\bmulti-?year\b",
        r"\bgross\s+margin\b|\bunit\s+economics\b",
        r"\bannual\s+license\b|\binspection-as-a-service\b|\bper\s+asset\b",
    ],
    "exit_sinyali": [
        r"\bacquisition\b|\bstrategic\s+partnership\b|\bjoint\s+venture\b",
        r"\boem\s+partner\b|\bglobal\s+rollout\b|\bipo\b",
        r"\bfortune\s*500\b|\btier-?1\b|\bcommercial\s+deployment\b|\bfleet\b",
    ],
}

CVC_KRITER_AD = {
    "asama_degerleme_uyumu": "Aşama & Değerleme",
    "stratejik_sinerji": "Stratejik Sinerji",
    "sendikasyon_kalitesi": "CVC Sendikasyon",
    "teknolojik_hendek_moat": "IP Moat & ARR",
    "cikis_exit_potansiyeli": "M&A Exit Potansiyeli",
}


class CleanHTMLTextExtractor(html.parser.HTMLParser):
    """Dış web sayfasından başlık, meta açıklama, linkler ve görünür metni çıkarır."""

    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self._skip_depth = 0
        self._in_title = False
        self.title = ""
        self.description = ""
        self.text_parts: list[str] = []
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if t in ("script", "style", "noscript", "svg"):
            self._skip_depth += 1
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            name = attr_map.get("name", "").lower()
            prop = attr_map.get("property", "").lower()
            if name == "description" or prop == "og:description":
                if not self.description and attr_map.get("content"):
                    self.description = attr_map["content"].strip()
        elif t == "a" and "href" in attr_map:
            href = attr_map["href"].strip()
            if href and not href.startswith(("#", "mailto:", "tel:", "javascript:")):
                joined = urllib.parse.urljoin(self.base_url, href)
                self.links.append(joined)

    def handle_endtag(self, tag: str):
        t = tag.lower()
        if t in ("script", "style", "noscript", "svg"):
            if self._skip_depth > 0:
                self._skip_depth -= 1
        elif t == "title":
            self._in_title = False
        elif t in ("p", "div", "li", "h1", "h2", "h3", "h4", "section", "br"):
            self.text_parts.append("\n")

    def handle_data(self, data: str):
        if self._skip_depth > 0:
            return
        cleaned = re.sub(r"\s+", " ", data).strip()
        if not cleaned:
            return
        if self._in_title and not self.title:
            self.title = cleaned
        self.text_parts.append(cleaned)


def _atomik_yaz_text(yol: Path, metin: str):
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(metin, encoding="utf-8")
    os.replace(gecici, yol)


def takip_yukle() -> dict:
    with STORAGE_LOCK:
        if not TAKIP_JSON.exists():
            return {
                "meta": {},
                "aksiyonlar": [],
                "poc_sozlesmeler": [],
                "degisiklik_gunlugu": [],
                "hizli_notlar": [],
            }
        return json.loads(TAKIP_JSON.read_text(encoding="utf-8"))


def takip_kaydet(veri: dict):
    with STORAGE_LOCK:
        veri.setdefault("meta", {})
        veri["meta"]["son_guncelleme"] = dt.datetime.now().isoformat(timespec="seconds")
        veri["meta"]["aksiyon_sayisi"] = len(veri.get("aksiyonlar", []))
        veri["meta"]["poc_sozlesme_sayisi"] = len(veri.get("poc_sozlesmeler", []))
        veri["meta"]["degisiklik_sayisi"] = len(veri.get("degisiklik_gunlugu", []))
        _atomik_yaz_text(TAKIP_JSON, json.dumps(veri, ensure_ascii=False, indent=2))


def osint_hepsini_yukle() -> dict[str, dict]:
    sonuc: dict[str, dict] = {}
    if not OSINT_DIR.exists():
        return sonuc
    for p in sorted(OSINT_DIR.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            sonuc[p.stem] = d
        except Exception:
            continue
    return sonuc


def son_csv_bul() -> str:
    rapor_dir = KOK / "raporlar"
    if not rapor_dir.exists():
        return ""
    dosyalar = sorted(rapor_dir.glob("radar_*.csv"), reverse=True)
    return dosyalar[0].name if dosyalar else ""


def radar_csv_uret(kayitlar: dict, sluglar: list[str] | None = None) -> bytes:
    """Radar kayıtlarını (isteğe bağlı slug listesine göre filtreli) Türkçe Excel uyumlu CSV baytları olarak üretir."""
    if sluglar:
        secilen_set = {s.strip() for s in sluglar if s and s.strip()}
        ks = [v for slug_k, v in kayitlar.items() if slug_k in secilen_set]
    else:
        ks = list(kayitlar.values())
    ks.sort(key=lambda x: x.get("skor", 0), reverse=True)

    kolonlar = (
        [
            "PoC Skoru", "Öneri", "CVC Skoru", "CVC Kararı", "Karar Durumu",
            "Uzman Kararı", "Önerilen Sonraki Adım", "Startup", "Web", "Ülke",
            "Kuruluş", "Tip", "Alan", "Alt alan", "Özet", "Tüpraş use case",
            "ATEX/IECEx", "Sertifika detay", "Deployment", "Veri lokasyonu",
            "Entegrasyonlar", "Referanslar", "Toplam fon", "Son tur",
            "Yatırımcılar", "TRL", "TR partner", "Fiyat bilgisi",
        ]
        + [radar.KRITER_AD[x] for x in radar.AGIRLIKLAR]
        + ["Kırmızı bayraklar", "Açık sorular", "Güven", "Portföyde", "Tarama tarihi", "Kaynaklar"]
    )

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(kolonlar)
    for k in ks:
        fon = k.get("fon", {}) or {}
        tv = ((k.get("fincept") or {}).get("tupras_ventures")) or {}
        uz = k.get("uzman_yorumu") or {}
        saha = k.get("saha", {}) or {}
        mim = k.get("mimari", {}) or {}
        puanlar = k.get("puanlar", {}) or {}
        w.writerow(
            [
                str(k.get("skor", 0)).replace(".", ","),
                k.get("oneri", ""),
                str(tv.get("cvc_skor", "")).replace(".", ","),
                tv.get("karar", ""),
                k.get("karar_durumu", "Aday"),
                uz.get("karar_etiketi", ""),
                uz.get("sonraki_adim", ""),
                k.get("ad", ""),
                k.get("web", ""),
                k.get("ulke", ""),
                k.get("kurulus_yili", ""),
                k.get("tip", ""),
                k.get("alan", ""),
                k.get("alt_alan", ""),
                k.get("ozet", ""),
                " | ".join(k.get("tupras_use_case") or []),
                saha.get("atex_iecex", ""),
                saha.get("sertifika_detay", ""),
                mim.get("deployment", ""),
                mim.get("veri_lokasyonu", ""),
                mim.get("entegrasyonlar", ""),
                " | ".join(
                    f"{r.get('musteri')} ({r.get('tur')}, {r.get('kaynak_turu')})"
                    for r in (k.get("referanslar") or [])
                ),
                fon.get("toplam", ""),
                fon.get("son_tur", ""),
                ", ".join(fon.get("yatirimcilar") or []),
                k.get("trl", ""),
                k.get("tr_partner", ""),
                k.get("fiyat_bilgisi", ""),
            ]
            + [puanlar.get(x, "") for x in radar.AGIRLIKLAR]
            + [
                radar._bayrak_metni(k),
                " | ".join(k.get("acik_sorular") or []),
                k.get("guven", ""),
                "Evet" if k.get("portfoyde") else "Hayır",
                k.get("tarama_tarihi", ""),
                " | ".join(s.get("url", "") for s in (k.get("kaynaklar") or [])),
            ]
        )
    return buf.getvalue().encode("utf-8-sig")


_DISALLOWED_HOST_SUFFIXES = (".local", ".internal", ".lan", ".localhost", ".home", ".arpa")


def guvenli_dis_url_mi(raw_url: str) -> tuple[bool, str]:
    """Dış HTTP istekleri öncesi SSRF koruması: yerel, özel, loopback ve metadata IP'lerini engeller."""
    u = (raw_url or "").strip()
    if not u:
        return False, "Boş URL."
    if "://" not in u:
        u = "https://" + u
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False, "Yalnızca http veya https adresleri kabul edilir."
    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host or host == "localhost" or host.endswith(_DISALLOWED_HOST_SUFFIXES):
        return False, f"Yerel veya iç ağ alan adına erişim engellendi ({host})."
    addrs = []
    try:
        addrs = [ipaddress.ip_address(host)]
    except ValueError:
        try:
            for info in socket.getaddrinfo(host, None):
                ip_s = info[4][0].split("%")[0]
                addrs.append(ipaddress.ip_address(ip_s))
        except Exception:
            addrs = []
    for addr in addrs:
        if (
            addr.is_private
            or addr.is_loopback
            or addr.is_link_local
            or addr.is_multicast
            or addr.is_reserved
            or addr.is_unspecified
        ):
            return False, f"İç ağ veya özel IP adresine erişim güvenlik duvarı tarafından engellendi ({addr})."
    return True, u


def guvenli_url_dogrula(raw_url: str) -> str:
    ok, res = guvenli_dis_url_mi(raw_url)
    return res if ok else ""


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        hedef = urllib.parse.urljoin(req.full_url, newurl)
        ok, neden = guvenli_dis_url_mi(hedef)
        if not ok:
            raise urllib.error.URLError(neden)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def sayfa_cek(url: str, timeout: int = 8) -> dict:
    """Tek bir genel web sayfasını SSRF kontrollü ve güvenli tarayıcı başlıklarıyla çeker (iç veri içermez)."""
    ok, temiz_veya_hata = guvenli_dis_url_mi(url)
    if not ok:
        return {"url": url, "status": 0, "ok": False, "error": temiz_veya_hata}
    try:
        req = urllib.request.Request(
            temiz_veya_hata,
            headers={
                "User-Agent": BROWSER_UA,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9,tr;q=0.8",
            },
        )
        opener = urllib.request.build_opener(SafeRedirectHandler())
        with opener.open(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            ct = resp.headers.get("Content-Type", "")
            raw = resp.read(450_000)
            if "html" not in ct.lower() and "text" not in ct.lower() and ct:
                return {"url": temiz_veya_hata, "status": status, "ok": False, "error": f"HTML dışı içerik: {ct}"}
            html_str = raw.decode("utf-8", errors="replace")
            parser = CleanHTMLTextExtractor(temiz_veya_hata)
            parser.feed(html_str)
            metin = re.sub(r"\n{2,}", "\n", " ".join(parser.text_parts))
            return {
                "url": temiz_veya_hata,
                "status": status,
                "ok": True,
                "title": parser.title,
                "description": parser.description,
                "text": metin[:40_000],
                "links": parser.links,
            }
    except urllib.error.HTTPError as e:
        return {"url": temiz_veya_hata, "status": e.code, "ok": False, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"url": temiz_veya_hata, "status": 0, "ok": False, "error": str(e)}


def cumle_baglami_bul(metin: str, kalip_listesi: list[str], limit: int = 4) -> list[dict]:
    bulgular: list[dict] = []
    gorulen_cumleler: set[str] = set()
    parcalar = re.split(r"(?<=[\.\!\?\n])\s+", metin)
    for parca in parcalar:
        satir = parca.strip()
        if len(satir) < 8 or len(satir) > 420:
            continue
        for kalip in kalip_listesi:
            m = re.search(kalip, satir, flags=re.IGNORECASE)
            if m:
                if satir not in gorulen_cumleler:
                    gorulen_cumleler.add(satir)
                    bulgular.append({"anahtar": m.group(0), "baglam": satir[:240]})
                break
        if len(bulgular) >= limit:
            break
    return bulgular


TLD_ULKE_HARITASI = {
    ".tr": "Türkiye",
    ".ch": "İsviçre",
    ".de": "Almanya",
    ".nl": "Hollanda",
    ".uk": "Birleşik Krallık",
    ".fr": "Fransa",
    ".es": "İspanya",
    ".be": "Belçika",
    ".il": "İsrail",
    ".no": "Norveç",
    ".se": "İsveç",
    ".fi": "Finlandiya",
    ".dk": "Danimarka",
    ".ca": "Kanada",
    ".au": "Avustralya",
    ".sg": "Singapur",
    ".jp": "Japonya",
    ".it": "İtalya",
}

ALAN_USE_CASE_SABLON = {
    "robotik-drone": [
        "İzmit ve İzmir rafinerilerinde Ex-proof otonom devriye, termal sıcaklık ve gaz kaçak tespiti",
        "Yüksek riskli / sıcak tank, kolon ve boru raflarında insan maruziyetini azaltan dijital muayene",
        "Tespit edilen anomalilerin SAP PM / bakım iş emirlerine otomatik aktarımı",
    ],
    "ot-siber": [
        "4 rafinerinin ICS/SCADA ağlarında pasif varlık envanteri, Purdue/MITRE haritalama ve zafiyet görünürlüğü",
        "Üretim süreçlerini kesmeden (%100 pasif SPAN/TAP) OT içi şüpheli yanal hareket tespiti",
        "Mevcut KoçSistem SOC / SIEM yapısına tek yönlü (air-gapped/on-prem uyumlu) uyarı akışı",
    ],
    "ndt-muayene": [
        "Yalıtım altı korozyon (CUI), tank tabanı ve yüksek basınç hatlarında et kalınlığı takibi",
        "Duruş (turnaround) öncesi kritik korozyon noktalarının risk bazlı bakım (RBI) önceliklendirmesi",
        "Manuel iskele/röntgen maliyetini ve iş izni süresini azaltan kalıcı veya robotik NDT taraması",
    ],
    "iiot-sensor": [
        "Patlayıcı saha (Zone 1/2) vana, pompa, eşanjör ve kompresörlerde sürekli titreşim/sıcaklık/akış izleme",
        "Kablolama gerektirmeyen LoRaWAN / WirelessHART veya enerji hasatlı sensör ağıyla düşük kurulum TCO",
        "Kestirimci bakım uyarılarının Tüpraş bakım ve güvenilirlik mühendisliğine akışı",
    ],
    "enerji-dekarb": [
        "Rafineri proses ısısı, buhar üretimi veya hidrojen/karbon yakalama süreçlerinde enerji verimliliği ve emisyon azaltımı",
        "Gerçek zamanlı yakıt/buhar optimizasyonu veya Kapsam 1-2 karbon yoğunluğu raporlaması",
        "Tüpraş 2050 Net Sıfır / Stratejik Dönüşüm yol haritası pilot doğrulaması",
    ],
    "ai-analitik": [
        "Proses tarihçisi (OSIsoft PI / PHD) ve bakım verileri üzerinde kestirimci arıza ve proses optimizasyonu",
        "Mühendislik, doküman analizi veya video/görüntü verisinden otonom anomali ve İSG uyumluluk tespiti",
        "On-prem / GPU sunucu üzerinde Tüpraş veri sınırları dışına çıkmadan kapalı devre yapay zekâ işletimi",
    ],
    "gomulu-edge": [
        "Saha kilitleme, iş izni (LOTO) veya lokal uç birimlerde gerçek zamanlı gömülü sensör işleme",
        "Enablon / iş izni akışıyla entegre düşük güç tüketimli saha donanımı",
        "Ağ kesintilerine dayanıklı store-and-forward veri tamponlama mimarisi",
    ],
}

ALAN_EKIPLER = {
    "robotik-drone": ["Bakım & Muayene (NDT) Mühendisliği", "Proses Emniyeti / İSG (ATEX)", "Rafineri İşletme", "BT / OT Ağ Güvenliği"],
    "ot-siber": ["OT Siber Güvenlik & KoçSistem SOC", "Rafineri Otomasyon (DCS/SCADA)", "BT Altyapı & SRM"],
    "ndt-muayene": ["Muayene (NDT) & Korozyon Mühendisliği", "Güvenilirlik & Bakım Planlama", "Proses Emniyeti (ATEX)"],
    "iiot-sensor": ["Otomasyon & Enstrümantasyon Ekibi", "Güvenilirlik & Kestirimci Bakım", "OT Network / BT Güvenlik"],
    "enerji-dekarb": ["Enerji Yönetimi & Proses Mühendisliği", "Sürdürülebilirlik & Karbonsuzlaşma Ekibi", "Tüpraş Ventures"],
    "ai-analitik": ["Veri Analitiği & Dijital Dönüşüm", "İlgili Rafineri Proses / Bakım Birimi", "BT / Bilgi Güvenliği (SRM)"],
    "gomulu-edge": ["İş İzni (Enablon) & İSG / Operasyon", "Bakım / Enstrümantasyon", "BT Güvenliği"],
}

ALAN_USE_CASE_SABLON["endustriyel-ai"] = ALAN_USE_CASE_SABLON["ai-analitik"]
ALAN_EKIPLER["endustriyel-ai"] = ALAN_EKIPLER["ai-analitik"]
ALAN_EKIPLER["goruntu-ai"] = ["Proses Emniyeti / İSG & Kamera İzleme", "Dijital Dönüşüm", "BT / Bilgi Güvenliği (SRM)"]
ALAN_EKIPLER["bilgi-ai"] = ["Kurumsal Bilgi & Mühendislik Dokümantasyonu", "Veri Analitiği", "BT / SRM"]
ALAN_EKIPLER["dijital-ikiz-3d"] = ["Mühendislik & Varlık Yönetimi", "Bakım Planlama", "BT / BIM"]

BILINEN_YATIRIMCILAR = [
    "Emerald", "Shell Ventures", "Saudi Aramco", "Aramco", "Equinor", "BP Ventures",
    "Chevron", "TotalEnergies", "ABB", "Bosch", "Rockwell", "Siemens", "Honeywell",
    "Bessemer", "Temasek", "BlackRock", "Sequoia", "Schneider", "Galp", "ADNOC",
]


def _ulke_tahmin_et(domain: str, metin: str) -> str:
    dom = (domain or "").lower()
    for tld, ulke in TLD_ULKE_HARITASI.items():
        if dom.endswith(tld):
            return ulke
    m = (metin or "").lower()
    harita = [
        ("İsviçre", r"\b(switzerland|zurich|zürich|lausanne|basel|geneva|\bag\b)\b"),
        ("Hollanda", r"\b(netherlands|dutch|delft|amsterdam|rotterdam|eindhoven|\bb\.?v\.?\b)\b"),
        ("Almanya", r"\b(germany|munich|berlin|hamburg|frankfurt|stuttgart|gmbh)\b"),
        ("Birleşik Krallık", r"\b(united kingdom|london|cambridge|oxford|manchester|edinburgh|\bltd\b)\b"),
        ("Türkiye", r"\b(türkiye|turkey|istanbul|ankara|kocaeli|izmir|teknopark|bilişim vadisi|a\.ş\.)\b"),
        ("Fransa", r"\b(france|paris|lyon|toulouse|grenoble|\bs\.a\.s\.?\b)\b"),
        ("İspanya", r"\b(spain|barcelona|madrid|bilbao|\bs\.l\.?\b)\b"),
        ("Belçika", r"\b(belgium|antwerp|brussels|ghent|leuven)\b"),
        ("İsrail", r"\b(israel|tel aviv|haifa|herzliya)\b"),
        ("Norveç", r"\b(norway|oslo|stavanger|trondheim)\b"),
        ("ABD", r"\b(united states|usa|houston|austin|boston|new york|san francisco|pittsburgh|silicon valley|delaware|\binc\.?\b)\b"),
    ]
    for ulke, kalip in harita:
        if re.search(kalip, m):
            return ulke
    return "Belirsiz (İlk görüşmede teyit)"


def _teknik_detay_cikar(alan: str, metin: str, osint: dict, ulke: str) -> dict:
    m = metin or ""
    m_low = m.lower()

    # ATEX / Sertifika
    yazilim_alanlar = ("ot-siber", "endustriyel-ai", "bilgi-ai", "goruntu-ai", "ai-analitik")
    atex_hits = re.findall(r"(atex(?:\s+zone\s*[012])?|iecex(?:\s+zone\s*[012])?|class\s*i\s*div\s*[12]|ex-?proof)", m, flags=re.IGNORECASE)
    if atex_hits:
        atex_val = "Var"
        sertifika_detay = ", ".join(sorted({x.strip() for x in atex_hits}))[:90]
    elif alan in yazilim_alanlar:
        atex_val = "Gerekmez"
        sertifika_detay = "Yazılım platformu (saha Ex-proof sensör/donanım içermez; mevcut ağ üzerinde çalışır)"
    else:
        atex_val = "Teyit edilmedi"
        sertifika_detay = "Web metninde açık ATEX/IECEx kodu yakalanamadı — sertifika no istenecek"

    # IP / Sıcaklık
    ip_hits = re.findall(r"\bIP6[5678]\b", m, flags=re.IGNORECASE)
    temp_hits = re.findall(r"-\d{1,2}\s*(?:to|ile|\.\.|-)\s*\+?\d{2}\s*°?[CF]", m, flags=re.IGNORECASE)
    ip_sicaklik = ", ".join(sorted(set(ip_hits + temp_hits)))[:80] or (
        "Yazılım / Veri Merkezi" if alan in yazilim_alanlar else "Endüstriyel IP66/67 beklenir (teyit edilecek)"
    )

    # Haberleşme / Protokoller
    prot_aday = ["WirelessHART", "LoRaWAN", "OPC UA", "Modbus", "PROFIBUS", "5G", "LTE", "Wi-Fi", "BLE", "MQTT", "SPAN", "TAP"]
    bulunan_prot = [p for p in prot_aday if re.search(rf"\b{re.escape(p)}\b", m, flags=re.IGNORECASE)]
    haberlesme = ", ".join(bulunan_prot[:5]) or (
        "Pasif SPAN / TAP ağ aynalama" if alan == "ot-siber" else "Endüstriyel Ethernet / Kablosuz (teyit edilecek)"
    )

    # Deployment & Veri Lokasyonu & Entegrasyon
    onprem = bool(re.search(r"\b(on-?prem(?:ise|ises)?|air-?gap(?:ped)?|self-hosted|local server)\b", m_low))
    cloud = bool(re.search(r"\b(cloud|saas|aws|azure|gcp)\b", m_low))
    if onprem and cloud:
        deployment = "Hibrit: On-prem / air-gapped veya Cloud seçeneği"
        veri_lok = "Tüpraş rafineri içi / air-gapped kurulum talep edilmeli"
    elif onprem:
        deployment = "On-prem / air-gapped destekli"
        veri_lok = "Müşteri rafineri / veri merkezi içi (%100 lokal)"
    elif cloud:
        deployment = "Bulut (SaaS) ağırlıklı — on-prem opsiyonu ilk görüşmede şart koşulmalı"
        veri_lok = "Tedarikçi bulutu (Tüpraş OT verisi için on-prem uyarlama gerekir)"
    else:
        deployment = "On-prem / hibrit kurulum kapasitesi teyit edilecek"
        veri_lok = "Tüpraş veri merkezi içi tercih edilir"

    enteg_aday = ["SAP", "OSIsoft PI", "AVEVA", "PHD", "SIEM", "Splunk", "QRadar", "Enablon", "REST API", "OPC UA", "Power BI"]
    bulunan_enteg = [e for e in enteg_aday if re.search(rf"\b{re.escape(e)}\b", m, flags=re.IGNORECASE)]
    entegrasyonlar = ", ".join(bulunan_enteg[:5]) or (
        "SIEM, SAP Asset Management, Firewall/Switch" if alan == "ot-siber" else "SAP PM, OSIsoft PI / PHD, REST API"
    )

    # Fonlama / Tur / Yatırımcılar
    fon_m = re.search(r"(\$|€|USD|EUR)\s*\d+(?:[\.,]\d+)?\s*(?:M|B|million|billion)?|\d+(?:[\.,]\d+)?\s*(?:M|million)\s*(?:USD|EUR|\$|€)", m, flags=re.IGNORECASE)
    fon_toplam = fon_m.group(0).strip() if fon_m else "Açık kaynakta doğrulanacak"
    tur_m = re.search(r"\b(Pre-?Seed|Seed|Series\s*[A-E]|Growth)\b", m, flags=re.IGNORECASE)
    son_tur = tur_m.group(0).strip() if tur_m else "Aşama teyit bekliyor"
    yats = [y for y in BILINEN_YATIRIMCILAR if y.lower() in m_low]

    # Kuruluş yılı (sayfa metninden "founded in 2016" veya Copyright)
    yil_m = re.search(r"(?:founded(?:\s+in)?|established|since)\s*(20[012]\d|199\d)", m_low)
    kurulus_yili = yil_m.group(1) if yil_m else ""

    # Alt alan
    alt_harita = {
        "robotik-drone": "Ex-Proof Otonom Saha Robotu / İHA",
        "ot-siber": "ICS / SCADA Ağ Görünürlüğü & Varlık Envanteri",
        "ndt-muayene": "Tahribatsız Muayene (NDT) & Korozyon İzleme",
        "iiot-sensor": "Endüstriyel Kablosuz IoT Sensör Ağı",
        "enerji-dekarb": "Dekarbonizasyon & Proses Enerji Optimizasyonu",
        "ai-analitik": "Endüstriyel Yapay Zekâ & Görüntü/Veri Analitiği",
        "gomulu-edge": "Gömülü Uç Sistem & İş İzni Donanımı",
    }

    tr_partner = "Türkiye yerleşik ekip / Doğrudan kurulum" if ulke == "Türkiye" else "Yerel entegratör / Gümrüklü PoC kapsamı görüşülecek"
    fiyat = "10–30K EUR PoC bütçe uyumu & RaaS/lisans teklifi ilk görüşmede istenecek"
    if "raas" in m_low or "subscription" in m_low:
        fiyat = "Abonelik / RaaS modeli sinyali var; 10–30K EUR rafineri PoC teklifi istenecek"

    return {
        "alt_alan": alt_harita.get(alan, "Endüstriyel Teknoloji"),
        "trl": "TRL 7-8" if (fon_toplam != "Açık kaynakta doğrulanacak" or onprem) else "TRL 6-7 (Doğrulanacak)",
        "kurulus_yili": kurulus_yili,
        "calisan": "",
        "atex_iecex": atex_val,
        "sertifika_detay": sertifika_detay,
        "ip_sicaklik": ip_sicaklik,
        "haberlesme": haberlesme,
        "deployment": deployment,
        "veri_lokasyonu": veri_lok,
        "entegrasyonlar": entegrasyonlar,
        "fon_toplam": fon_toplam,
        "son_tur": son_tur,
        "yatirimcilar": yats,
        "tr_partner": tr_partner,
        "fiyat_bilgisi": fiyat,
        "onprem_var": onprem,
        "cloud_var": cloud,
    }


def uzman_yorumu_uret(
    ad: str,
    alan: str,
    skor: float,
    oneri: str,
    cvc_skor: float,
    cvc_karar: str,
    saha: dict,
    mimari: dict,
    fon: dict,
    ic_eslesmeler: list | None = None,
    portfoy_list: list | None = None,
    osint_skor: int | None = None,
    puanlar: dict | None = None,
    alan_kanitlari: dict | None = None,
) -> dict:
    """Startup için Tüpraş uzman değerlendirmesi ve 3 adımlı ilerleme yol haritası üretir."""
    portfoy = portfoy_list if portfoy_list is not None else radar.portfoy_yukle()
    benzer_portfoy = [
        f"{p['ad']} ({p.get('asama', '')})"
        for p in portfoy
        if p.get("alan") == alan and radar.normalize(p.get("ad", "")) != radar.normalize(ad)
    ][:3]

    atex = (saha or {}).get("atex_iecex", "Belirsiz")
    deploy = (mimari or {}).get("deployment", "")
    onprem_ok = any(k in deploy.lower() for k in ("on-prem", "on prem", "air-gap", "pasif", "yerel"))
    ekipler = ALAN_EKIPLER.get(alan, ["Açık İnovasyon Ekibi", "İlgili Rafineri Birimi", "BT / Bilgi Güvenliği"])

    # En güçlü 2 ve en zayıf 2 kriter (kriter bazlı şeffaf gerekçe)
    guclu_kriterler: list[str] = []
    zayif_kriterler: list[str] = []
    kriter_cumlesi = ""
    if isinstance(puanlar, dict) and puanlar:
        sirali = sorted(
            [(k, int(puanlar.get(k, 3))) for k in radar.AGIRLIKLAR],
            key=lambda x: (x[1], radar.AGIRLIKLAR.get(x[0], 0)),
            reverse=True,
        )
        guclu_kriterler = [f"{radar.KRITER_AD.get(k, k)} ({v}/5)" for k, v in sirali[:2]]
        zayif_kriterler = [f"{radar.KRITER_AD.get(k, k)} ({v}/5)" for k, v in reversed(sirali[-2:])]
        kriter_cumlesi = f" En güçlü boyutlar: {', '.join(guclu_kriterler)}; geliştirilmesi/teyit edilmesi gereken boyutlar: {', '.join(zayif_kriterler)}."

    # Kanıt güven rozeti
    kanit_guveni = "Orta (Kısmi Açık Kaynak)"
    if isinstance(alan_kanitlari, dict) and alan_kanitlari:
        toplam_k = len(alan_kanitlari)
        dogrulanmis_k = sum(1 for v in alan_kanitlari.values() if isinstance(v, dict) and v.get("tur") in ("site", "osint", "hafiza"))
        oran = dogrulanmis_k / max(1, toplam_k)
        if oran >= 0.7:
            kanit_guveni = f"Yüksek ({dogrulanmis_k}/{toplam_k} alan kanıtlı)"
        elif oran >= 0.4:
            kanit_guveni = f"Orta ({dogrulanmis_k}/{toplam_k} alan kanıtlı)"
        else:
            kanit_guveni = f"Düşük ({dogrulanmis_k}/{toplam_k} alan kanıtlı – teyit şart)"

    # Net GO / KOŞULLU GO / NO-GO karar etiketi
    kritik_atex_eksik = alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge") and atex == "Yok"
    if skor >= 75 and not kritik_atex_eksik and (onprem_ok or alan in ("enerji-dekarb", "robotik-drone", "ndt-muayene")):
        karar_etiketi = "🟢 GO (PoC Başlat)"
    elif skor >= 60 and not kritik_atex_eksik:
        karar_etiketi = "🟡 KOŞULLU GO (Eksikleri Teyit Et)"
    else:
        karar_etiketi = "🔴 NO-GO / İZLE"

    # Özet Görüş
    durum_cumlesi = (
        f"{ad}, PoC teknik puanında {skor}/100 ({oneri}) seviyesinde."
        if skor >= 75
        else f"{ad}, mevcut kanıtlarla {skor}/100 ({oneri}) seviyesinde; ilerlemeden önce kritik açıkların kapanması gerekir."
    )
    mimari_cumlesi = (
        "On-prem / air-gapped veya pasif OT kurulumuna uygun görünmesi Tüpraş siber güvenlik kriterleri açısından önemli avantajdır."
        if onprem_ok
        else "OT/proses verisinin dış buluta çıkarılmaması kuralı nedeniyle on-prem veya tek yönlü veri akışı zorunlu tutulmalıdır."
    )
    kiyas_cumlesi = (
        f" Aynı teknoloji alanında geçmiş havuzumuzda {', '.join(benzer_portfoy)} bulunuyor — fiyat ve saha kabiliyeti bunlarla kıyaslanmalıdır."
        if benzer_portfoy
        else ""
    )
    if ic_eslesmeler:
        kiyas_cumlesi = f" Dikkat: Bu firma kurumsal hafızada zaten görünüyor ({ic_eslesmeler[0]['ad']} – {ic_eslesmeler[0]['asama']}); mevcut kayıtla birleştirilmelidir." + kiyas_cumlesi

    ozet_gorus = f"{durum_cumlesi} {mimari_cumlesi}{kriter_cumlesi}{kiyas_cumlesi}".strip()

    # 3 Adımlı İlerleme Planı
    adim1_odağı = (
        "Resmi ATEX/IECEx sertifika numarası ve en az 1 canlı rafineri referans mühendisi teyidini"
        if alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge") and atex != "Var"
        else "Referans rafineri kurulum mimarisini ve %100 on-prem / offline çalışma koşullarını"
    )
    adim2_hedef = (
        "İzmir veya İzmit rafinerisinde tek bir kritik ünite / dar kapsamlı saha bölgesinde 4-6 haftalık ölçülebilir PoC"
        if alan != "ot-siber"
        else "Üretim OT trafiğine müdahale etmeden yalnızca pasif SPAN/PCAP/mirror kopyası üzerinden PoC doğrulaması"
    )
    adim3_onlem = (
        f"KoçDiligence ön-skoru ({osint_skor}/100) düşük veya belirsizse ortaklık/kurumsal belgeler erkenden talep edilmeli;"
        if osint_skor is not None and osint_skor < 75
        else "Standart Tüpraş Mutual NDA + PoC/Demo Agreement imzası ve BT/SRM mimari onayı"
    )

    ilerleme_adimlari = [
        {
            "adim": "1. İlk Eleme & 30 Dk Teknik Görüşme",
            "detay": f"{ekipler[0]} ile birlikte 30 dakikalık teknik oturum açın; {adim1_odağı} ve 10–30K EUR PoC bütçe sınırına uyumunu masaya koyun.",
        },
        {
            "adim": "2. Dar Kapsamlı PoC & Ölçülebilir Başarı Kriteri",
            "detay": f"Geniş yaygınlaştırma öncesi {adim2_hedef} kurgulayın; net Go/No-Go KPI'larını (zaman kazanımı, tespit doğruluğu, TCO) yazılı bağlayın.",
        },
        {
            "adim": "3. Sözleşme, KoçDiligence & Güvenlik Kapısı",
            "detay": f"{adim3_onlem} olmadan rafineri içine cihaz/ajan sokmayın ve gerçek OT verisi paylaşmayın.",
        },
    ]

    # Ticari & CVC Stratejisi
    son_tur = ((fon or {}).get("son_tur") or "").lower()
    if cvc_skor >= 80:
        ticari_cvc = f"Çift Kulvar (PoC + Tüpraş Ventures): CVC skoru {cvc_skor}/100 ({cvc_karar}). Rafineri PoC'siyle sahada doğrulanırsa Tüpraş Ventures IC gündemine veya Emerald eş-yatırım radarına taşınabilir."
    elif any(x in son_tur for x in ("series d", "series e", "unicorn")) or "yatırım için geç" in (cvc_karar or "").lower():
        ticari_cvc = f"Sadece Tedarikçi / Venture Client Kulvarı: Şirket aşama/değerleme olarak Tüpraş Ventures yatırımı için geç evrede ({fon.get('toplam', '-')}). Yalnızca RaaS/yıllık abonelik PoC tedarikçisi olarak ilerlenmelidir."
    else:
        ticari_cvc = f"Önce PoC, Sonra İzleme (CVC {cvc_skor}/100): Doğrudan yatırım konuşmadan önce 10–30K EUR PoC ile rafinerideki operasyonel değeri kanıtlatın; başarı halinde Ventures ekibine devredin."

    # Kritik Eşikler
    esikler = []
    if alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge") and atex != "Var":
        esikler.append("Proses sahası (Zone 1/2) için ATEX/IECEx sertifikası olmadan saha denemesi yapılmaz.")
    if not onprem_ok:
        esikler.append("OT verisinin buluta çıktığı mimari SRM/BT'den geçmez; on-prem şartı aranmalıdır.")
    poc_dersi = PORTFOY_POC_DERSLERI.get(alan, "")
    if poc_dersi:
        esikler.insert(0, poc_dersi)
    esikler.append("PoC donanım/gümrük + lisans toplam maliyeti net 30K EUR tavanıyla karşılaştırılmalıdır.")

    return {
        "ozet_gorus": ozet_gorus,
        "karar_etiketi": karar_etiketi,
        "kanit_guveni": kanit_guveni,
        "guclu_kriterler": guclu_kriterler,
        "zayif_kriterler": zayif_kriterler,
        "ilgili_ekipler": ekipler,
        "benzer_portfoy": benzer_portfoy,
        "ilerleme_adimlari": ilerleme_adimlari,
        "ticari_ve_cvc_stratejisi": ticari_cvc,
        "kritik_esikler": esikler,
    }


def ventures_uzman_yorumu_uret(
    ad: str,
    alan: str,
    tv_cvc: dict,
    cvc_sinif: dict,
    portfoy_eslesme: list | None = None,
    fon: dict | None = None,
    ventures_notlari: dict | None = None,
    kirmizi_bayraklar: list | None = None,
    osint_skor: int | None = None,
    kanit_guveni: str = "Orta",
) -> dict:
    """Tüpraş Ventures (CVC Yatırım Komitesi) merceğinden yatırım değerlendirmesi ve 3 adımlı IC planı üretir."""
    tv_cvc = tv_cvc or {}
    cvc_sinif = cvc_sinif or {}
    fon = fon or {}
    ventures_notlari = ventures_notlari or {}
    kriter_puanlari = tv_cvc.get("kriter_puanlari") or {}
    cvc_skor = float(tv_cvc.get("cvc_skor") or 60.0)
    p_stage = int(kriter_puanlari.get("asama_degerleme_uyumu", 3))

    sirali = sorted(
        [(k, int(kriter_puanlari.get(k, 3))) for k in CVC_KRITER_AD],
        key=lambda x: x[1],
        reverse=True,
    )
    guclu_kriterler = [f"{CVC_KRITER_AD[k]} ({v}/5)" for k, v in sirali[:2]]
    zayif_kriterler = [f"{CVC_KRITER_AD[k]} ({v}/5)" for k, v in reversed(sirali[-2:])]

    if p_stage <= 1:
        karar_etiketi = "SADECE POC / GEÇ AŞAMA"
    elif cvc_skor >= 80 and p_stage >= 4:
        karar_etiketi = "IC GÜNDEMİ (GO)"
    elif cvc_skor >= 68:
        karar_etiketi = "STRATEJİK İZLEME"
    else:
        karar_etiketi = "PAS / YATIRIMA UYGUN DEĞİL"

    send_list = (cvc_sinif.get("tier_a") or []) + (cvc_sinif.get("tier_b") or []) + (cvc_sinif.get("tier_c") or [])
    send_ozet = (
        f"Sendikasyonda {', '.join(send_list[:3])} bulunuyor."
        if send_list
        else "Kurumsal enerji/endüstriyel CVC sendikasyonu henüz teyit edilmedi; Emerald LP kanalı sorgulanmalı."
    )
    cakisma_var = any((p.get("iliski_tipi") or "").startswith("Doğrudan Çakışma") for p in (portfoy_eslesme or []))
    benzer_portfoy = [
        f"{p.get('portfoy_sirket')} ({p.get('iliski_tipi')})"
        for p in (portfoy_eslesme or [])
        if p.get("portfoy_sirket")
    ][:4]
    portfoy_cumlesi = (
        f" Dikkat: Mevcut Tüpraş Ventures portföyüyle doğrudan kesişim kontrolü gerekiyor ({benzer_portfoy[0]})."
        if cakisma_var and benzer_portfoy
        else (f" Portföy sinerjisi: {', '.join(benzer_portfoy[:2])}." if benzer_portfoy else "")
    )
    not_ek = ""
    if ventures_notlari.get("degerleme_bilet") or ventures_notlari.get("gelir_arr"):
        parcalar = [x for x in (ventures_notlari.get("degerleme_bilet"), ventures_notlari.get("gelir_arr")) if x]
        not_ek = f" Yatırım notları: {' | '.join(parcalar)}."

    ozet_gorus = (
        f"{ad}, Tüpraş Ventures CVC skorunda {cvc_skor}/100 ({karar_etiketi}) seviyesinde. "
        f"{tv_cvc.get('stage_not') or ''} {send_ozet}{portfoy_cumlesi}{not_ek}"
    ).strip()

    ilgili_ekipler = [
        "Tüpraş Ventures Yatırım Ekibi",
        "Emerald LP / Sendikasyon Kanalı",
        "Tüpraş Açık İnovasyon (Saha Doğrulama)",
        "Koç Holding Hukuk & IP DD",
    ]
    alan_ek = ALAN_EKIPLER.get(alan) or []
    if alan_ek:
        ilgili_ekipler.append(alan_ek[0])

    ilerleme_adimlari = [
        {
            "adim": "1. Kurucu, Cap Table & Değerleme Görüşmesi",
            "detay": f"Son tur ({fon.get('son_tur') or 'Aşama'}) değerlemesi, mevcut runway/burn rate, pro-rata hakları ve bir sonraki tur zamanlamasını teyit edin.",
        },
        {
            "adim": "2. Açık İnovasyon + Emerald Sendikasyon Doğrulaması",
            "detay": f"{ad} için rafineri pilotu (lighthouse customer) değerini Açık İnovasyon ile ölçün; Emerald LP ve mevcut Tier-A/B ortak yatırımcılardan referans kontrolü alın.",
        },
        {
            "adim": "3. IC Deal Teaser, IP/FTO & Hukuki DD",
            "detay": "Patent mülkiyeti/spin-off lisans hakları, Tüpraş Ventures portföy çakışma analizi ve KoçDiligence (OSINT: "
            + (f"{osint_skor}/100" if osint_skor is not None else "bekliyor")
            + ") çıktılarıyla IC Deal Teaser hazırlayın.",
        },
    ]

    ticari_cvc = (
        f"{tv_cvc.get('aksiyon') or ''} Potansiyel M&A Çıkış Alıcıları: {tv_cvc.get('potansiyel_alicilar') or '-'}."
    ).strip()

    esikler = []
    if cakisma_var:
        esikler.append("Mevcut Tüpraş Ventures portföy şirketiyle (örn. AISField / Aqualung / Verdagy) ürün & müşteri çakışması IC öncesi çözülmelidir.")
    if p_stage <= 1:
        esikler.append("Değerleme/aşama CVC bilet bandının üzerinde: yatırım yerine yalnızca Açık İnovasyon PoC/tedarikçi kulvarında ilerleyin.")
    else:
        esikler.append("Pre-money değerleme, hedef bilet büyüklüğü ve minimum 18 ay runway teyit edilmelidir.")
    esikler.append("ARR, brüt marj (%65+ yazılım / donanım RaaS birim ekonomisi) ve müşteri yoğunlaşma riski doğrulanmalıdır.")
    esikler.append("Çekirdek patent ailesi üzerinde üçüncü taraf FTO (Freedom to Operate) ve üniversite spin-off lisans kısıtı bulunmamalıdır.")
    if kirmizi_bayraklar and any(b.get("kritik") for b in kirmizi_bayraklar if isinstance(b, dict)):
        esikler.append("Kritik kırmızı bayraklar çözülmeden Term Sheet / IC onayı verilmemelidir.")

    return {
        "ozet_gorus": ozet_gorus,
        "karar_etiketi": karar_etiketi,
        "kanit_guveni": kanit_guveni,
        "guclu_kriterler": guclu_kriterler,
        "zayif_kriterler": zayif_kriterler,
        "ilgili_ekipler": ekipler if False else ilgili_ekipler[:5],
        "benzer_portfoy": benzer_portfoy,
        "ilerleme_adimlari": ilerleme_adimlari,
        "ticari_ve_cvc_stratejisi": ticari_cvc,
        "kritik_esikler": esikler,
    }


# Aktif PoC ve 60 şirketlik portfoy.csv deneyimlerinden çıkarılmış alan bazlı kıyas kuralları
PORTFOY_POC_DERSLERI = {
    "robotik-drone": "Kewazo/Alerion dersi: ATEX Zone 1/2 belgesi olmayan robot/drone proses sahasına giremez; UN3480 batarya gümrük süresi ve Ex-proof muhafaza baştan doğrulanmalı.",
    "ot-siber": "Ironloop/Claroty dersi: Üretim OT ağına yalnızca %100 pasif (SPAN/TAP) veya fiziksel veri diyodu ile bağlanılmalı; aktif PLC sorgulaması yasaktır.",
    "ndt-muayene": "Eddyfi/CorrosionRADAR/3-Sci dersi: Sabit vs mobil prob TCO farkı, sürekli çalışma sıcaklığı (°C) ve ATEX/CUI erişimi net kıyaslanmalı.",
    "iiot-sensor": "Aloxy/AEInnova dersi: Mevcut LoRaWAN/WirelessHART gateway altyapısıyla uyumluluk (TCO düşürür) ve pil ömrü/enerji hasadı sahada test edilmeli.",
    "gomulu-edge": "RotIoT/Tapa İzleme dersi: Enablon/iş izni entegrasyonu, store-and-forward tamponlama ve yerel PLC/DCS sürücü desteği kritik eşiktir.",
    "endustriyel-ai": "UptimeAI/Archimetis dersi: OT ve proses verisi dış buluta çıkamaz; %100 on-prem / air-gapped çalışmayan SaaS modelleri SRM kapısından geçmez.",
    "bilgi-ai": "Co-One/contextere dersi: Bulut LLM ve Azure-native RAG yerine lokal/on-prem LLM çalıştırma ve prompt-injection güvenliği zorunludur.",
    "goruntu-ai": "Khenda Vision/Grandperspective dersi: Mevcut CCTV üzerinde on-prem GPU çalıştırma şarttır; bulut panoya görüntü gönderen SaaS elenmelidir.",
    "dijital-ikiz-3d": "SAMP.AI/Render-a dersi: Tarama donanımının Ex-proof kısıtı ve AWS bulut barındırma engeli (offline/on-prem masaüstü opsiyonu) kontrol edilmeli.",
    "enerji-dekarb": "AtmosZero/Enurgen/Waterwhelm dersi: Buhar sıcaklığı (165-200°C), elektrik OPEX/COP verimi ve mevcut Tüpraş Ventures portföy çakışması mutlaka değerlendirilmelidir.",
}

_ALAN_KELIME_KURALLARI: dict[str, list[tuple[str, int]]] = {
    "ot-siber": [
        (r"\bot\s+security\b|\bot\s+cybersecurity\b|\bics\s+security\b|\bscada\s+security\b", 6),
        (r"\biec\s*62443\b|\bdata\s+diode\b|\bpurdue\b|\bnis2\b", 5),
        (r"\bindustrial\s+cyber|\bcybersecurity\b|\bpassive\s+span\b|\bplc\s+security\b", 4),
    ],
    "robotik-drone": [
        (r"\bquadruped\b|\banymal\b|\bconfined\s+space\s+drone\b|\bclimbing\s+robot\b", 6),
        (r"\binspection\s+robot\b|\bautonomous\s+drone\b|\bcrawler\b|\btdlas\b", 5),
        (r"\brobot(?:ics|ic)?\b|\bdrone\b|\buav\b", 3),
    ],
    "ndt-muayene": [
        (r"\bultrasonic\s+thickness\b|\bguided\s+wave\b|\bnon-?destructive\b|\bpaut\b|\bemat\b|\bcui\b", 6),
        (r"\bcorrosion\s+(?:monitoring|under\s+insulation)\b|\bwall\s+thickness\b|\bsmart\s+pig\b|\bheat\s+exchanger\b", 5),
        (r"\bndt\b|\bultrasonic\b|\bcorrosion\b|\bradiograph\b|\bapi\s*58[01]\b|\bapi\s*653\b", 4),
    ],
    "iiot-sensor": [
        (r"\blorawan\b|\bwirelesshart\b|\bvalve\s+position\b|\bsteam\s+trap\b|\benergy\s+harvesting\b", 6),
        (r"\bwireless\s+(?:sensor|vibration)\b|\bacoustic\s+camera\b|\buwb\b|\brtls\b", 5),
        (r"\biiot\b|\bvibration\s+sensor\b|\btransmitter\b", 3),
    ],
    "gomulu-edge": [
        (r"\bdigital\s+loto\b|\blockout\b|\bsmart\s+padlock\b|\bprivate\s+5g\b", 6),
        (r"\bedge\s+gateway\b|\bstore-?and-?forward\b|\bopc\s*ua\b|\bembedded\b", 5),
        (r"\bedge\s+platform\b|\bindustrial\s+edge\b|\bmqtt\s+broker\b", 4),
    ],
    "goruntu-ai": [
        (r"\boptical\s+gas\s+imaging\b|\bogi\b|\bppe\s+detection\b|\bworkplace\s+safety\s+ai\b", 6),
        (r"\bcomputer\s+vision\b|\bvideo\s+analytics\b|\bcctv\b|\brtsp\b|\bfire\s+detection\b", 4),
        (r"\bcamera\s+ai\b|\bthermal\s+camera\b", 3),
    ],
    "dijital-ikiz-3d": [
        (r"\bpoint\s+cloud\b|\blaser\s+scan(?:ning)?\b|\bp&id\b|\bdexpi\b|\bas-?built\b", 6),
        (r"\b3d\s+digital\s+twin\b|\bslam\s+lidar\b|\bphotogrammetry\b", 5),
        (r"\bdigital\s+twin\b|\blidar\b", 3),
    ],
    "bilgi-ai": [
        (r"\bmaintenance\s+copilot\b|\bfrontline\s+worker\b|\bprompt\s+injection\b|\brag\b", 6),
        (r"\bknowledge\s+(?:graph|base|ai)\b|\bwork\s+order\b|\bsop\b|\bllm\s+security\b", 5),
        (r"\benterprise\s+search\b|\bai\s+assistant\b", 3),
    ],
    "endustriyel-ai": [
        (r"\belectrical\s+signature\b|\bclosed-?loop\b|\bpredictive\s+maintenance\b|\bosisoft\b", 6),
        (r"\bmachine\s+health\b|\btime-?series\s+analytics\b|\bprocess\s+optimization\b|\bhistorian\b", 5),
        (r"\bindustrial\s+ai\b|\bdataops\b|\banomaly\s+detection\b", 4),
    ],
    "enerji-dekarb": [
        (r"\belectroly[sz]er\b|\bgreen\s+hydrogen\b|\bcarbon\s+capture\b|\bccus\b|\bsaf\b|\be-?fuel\b", 6),
        (r"\bheat\s+battery\b|\bthermal\s+energy\s+storage\b|\bheat\s+pump\b|\bzero\s+liquid\s+discharge\b|\bzld\b", 5),
        (r"\bhydrogen\b|\bdecarboni[sz]ation\b|\bmembrane\s+separation\b|\bwastewater\b|\bammonia\b|\bcbam\b", 4),
    ],
}


def _on_alan_tahmin_et(metin_low: str) -> tuple[str, str]:
    """Kelime sınırlı (\\b) ağırlıklı puanlamayla 10 resmi alandan en doğrusunu seçer ('ics' alt-dize hatası yok)."""
    if not metin_low:
        return "endustriyel-ai", "Varsayılan sınıflandırma"
    en_iyi_alan = "endustriyel-ai"
    en_iyi_puan = 0
    for alan_kod, kurallar in _ALAN_KELIME_KURALLARI.items():
        puan = sum(agirlik for pat, agirlik in kurallar if re.search(pat, metin_low, flags=re.IGNORECASE))
        if puan > en_iyi_puan:
            en_iyi_puan = puan
            en_iyi_alan = alan_kod
    if en_iyi_puan <= 0:
        return "endustriyel-ai", "Varsayılan sınıflandırma"
    return en_iyi_alan, f"Kelime-sınırlı teknik sinyal eşleşmesi (güven: {en_iyi_puan})"


def otomatik_scout_analizi(url: str, ad: str, pasted_text: str = "", lens: str = "inovasyon") -> dict:
    """Verilen dış startup URL'si üzerinde canlı sayfa taraması + Flowsint OSINT + Dual-Lens (Açık İnovasyon & Tüpraş Ventures) analiz üretir."""
    lens_modu = "ventures" if lens == "ventures" else "inovasyon"
    temiz_url = guvenli_url_dogrula(url)
    if not temiz_url:
        raise ValueError("Geçerli bir http/https URL adresi veya alan adı giriniz.")

    domain = osint_enrich.clean_domain(temiz_url)
    tahmini_ad = (ad or "").strip()
    if not tahmini_ad:
        kok_parca = domain.split(".")[0]
        tahmini_ad = kok_parca.upper() if len(kok_parca) <= 4 else kok_parca.capitalize()

    # 1) İç veritabanlarında mükerrer kontrol (Tamamen lokal çalışır, dışa veri sızmaz)
    eslesmeler = radar.eslesme_bul(tahmini_ad)
    db_kayitlar = radar.db_yukle().get("kayitlar", {})
    if not eslesmeler and domain:
        for rec in db_kayitlar.values():
            if domain in (rec.get("web") or "").lower():
                eslesmeler.append(("radar", rec["ad"], 1.0, rec))

    mevcut_radar = None
    mevcut_portfoy = None
    ic_eslesmeler = []
    for kaynak, e_ad, oran, obje in eslesmeler[:5]:
        if kaynak == "radar" and mevcut_radar is None:
            mevcut_radar = obje
        if kaynak == "portföy" and mevcut_portfoy is None:
            mevcut_portfoy = obje
        ic_eslesmeler.append(
            {
                "kaynak": kaynak,
                "ad": e_ad,
                "oran": round(float(oran), 2),
                "asama": obje.get("asama", obje.get("oneri", "")),
                "ozet": obje.get("ozet", "")[:180],
            }
        )

    takip = takip_yukle()
    ilgili_aksiyonlar = [
        {"id": a["id"], "sirket": a["sirket"], "durum": a["durum"], "oncelik": a["oncelik"]}
        for a in takip.get("aksiyonlar", [])
        if radar.normalize(tahmini_ad) in radar.normalize(a.get("sirket", ""))
    ][:5]

    # 2) Dış web sayfalarını ve pasif OSINT'i paralel çek (kaydet=False; kalıcı diske yalnızca kayıtta yazılır)
    cekilen_sayfalar: list[dict] = []
    ana_sayfa = sayfa_cek(temiz_url, timeout=6)
    if not ana_sayfa.get("ok") and ana_sayfa.get("status") in (0, 404) and "engellendi" not in (ana_sayfa.get("error") or "").lower():
        parsed_u = urllib.parse.urlparse(temiz_url)
        host = parsed_u.netloc
        alt_host = host[4:] if host.startswith("www.") else f"www.{host}"
        alt_url = parsed_u._replace(netloc=alt_host).geturl()
        deneme = sayfa_cek(alt_url, timeout=6)
        if deneme.get("ok"):
            ana_sayfa = deneme
            temiz_url = alt_url
    cekilen_sayfalar.append(ana_sayfa)

    base_origin = f"{urllib.parse.urlparse(temiz_url).scheme}://{urllib.parse.urlparse(temiz_url).netloc}"
    if lens_modu == "ventures":
        hedef_yollar = ["/investors", "/company", "/about", "/team", "/leadership", "/pricing", "/partners", "/news", "/technology", "/solutions"]
        path_anahtarlar = ("invest", "company", "about", "team", "leader", "pricing", "partner", "news", "press", "fund", "tech", "solution")
    else:
        hedef_yollar = ["/about", "/technology", "/product", "/products", "/solutions", "/security", "/customers", "/case-studies", "/news", "/press", "/careers", "/sitemap.xml"]
        path_anahtarlar = ("about", "tech", "product", "solution", "security", "atex", "platform", "customer", "case", "press", "career", "whitepaper", "cert")
    aday_linkler: list[str] = []
    if ana_sayfa.get("ok"):
        for lnk in ana_sayfa.get("links", []):
            p = urllib.parse.urlparse(lnk)
            if osint_enrich.clean_domain(lnk) == domain and any(k in p.path.lower() for k in path_anahtarlar):
                if lnk not in aday_linkler and lnk.rstrip("/") != temiz_url.rstrip("/") and not p.path.lower().endswith(".pdf"):
                    aday_linkler.append(lnk)

        for yol in hedef_yollar:
            tam = urllib.parse.urljoin(base_origin, yol)
            if tam not in aday_linkler and tam.rstrip("/") != temiz_url.rstrip("/"):
                aday_linkler.append(tam)

    # Paralel görevler: alt sayfalar + pasif OSINT (kaydet=False)
    alt_futures = [_SCOUT_POOL.submit(sayfa_cek, u, 5) for u in aday_linkler[:5]]
    osint_future = _SCOUT_POOL.submit(osint_enrich.calistir_tek, temiz_url, tahmini_ad, None, False)

    for fut in alt_futures:
        try:
            res = fut.result(timeout=7)
            if res.get("ok"):
                cekilen_sayfalar.append(res)
        except Exception:
            pass

    # PDF datasheet/sertifika linklerini ve güvenli dış araştırma sorgu linklerini topla
    pdf_belgeler: list[dict] = []
    gorulen_pdf: set[str] = set()
    for s_pg in cekilen_sayfalar:
        for lnk in s_pg.get("links", []) or []:
            p_l = urllib.parse.urlparse(lnk)
            if p_l.path.lower().endswith(".pdf") and lnk not in gorulen_pdf:
                gorulen_pdf.add(lnk)
                dosya_ad = urllib.parse.unquote(p_l.path.rsplit("/", 1)[-1]) or "Teknik Doküman.pdf"
                pdf_belgeler.append({"url": lnk, "baslik": dosya_ad[:80]})

    q_ad = urllib.parse.quote_plus(tahmini_ad)
    q_dom = urllib.parse.quote_plus(domain)
    dis_arastirma_linkleri = [
        {"etiket": "🔬 Google Patents", "url": f"https://patents.google.com/?assignee={q_ad}", "aciklama": "Patent ve IP portföyü"},
        {"etiket": "🇪🇺 Espacenet (EPO)", "url": f"https://worldwide.espacenet.com/patent/search?q=pa%3D%22{q_ad}%22", "aciklama": "Avrupa Patent Ofisi kayıtları"},
        {"etiket": "💻 GitHub / Açık Kaynak", "url": f"https://github.com/search?q={q_ad}&type=repositories", "aciklama": "SDK / açık kaynak repoları"},
        {"etiket": "🌐 Wikipedia / Genel", "url": f"https://en.wikipedia.org/w/index.php?search={q_ad}", "aciklama": "Kurumsal arka plan"},
        {"etiket": "🔒 SSL crt.sh", "url": f"https://crt.sh/?q={q_dom}", "aciklama": "Subdomain & sertifika geçmişi"},
    ]

    sayfa_metinleri = "\n".join(
        f"{s.get('title', '')}. {s.get('description', '')}. {s.get('text', '')}"
        for s in cekilen_sayfalar
        if s.get("ok")
    )
    ek_metin = (pasted_text or "").strip()
    birlesik_metin = (sayfa_metinleri + "\n" + ek_metin).strip()

    engellenen_uyari = ""
    if not ana_sayfa.get("ok") and not ek_metin:
        st = ana_sayfa.get("status", 0)
        if st in (403, 429):
            engellenen_uyari = (
                f"Hedef site otomatik isteğe HTTP {st} koruma yanıtı verdi. Flowsint OSINT ve bilinen saha verileri çalıştırıldı; "
                "daha fazla detay için metni yukarıdaki yapıştırma kutusuna ekleyebilirsiniz."
            )
        else:
            engellenen_uyari = (
                f"Ana sayfa çekilemedi ({ana_sayfa.get('error', 'Hata')}). Flowsint OSINT çalıştırıldı; varsa ek metni yapıştırabilirsiniz."
            )

    sinyaller: dict[str, list[dict]] = {}
    toplam_sinyal = 0
    for kat, kaliplar in SANAYI_SINYAL_KALIPLARI.items():
        bul = cumle_baglami_bul(birlesik_metin, kaliplar, limit=5)
        sinyaller[kat] = bul
        toplam_sinyal += len(bul)

    try:
        osint = osint_future.result(timeout=12)
    except Exception as e:
        osint = {
            "ad": tahmini_ad,
            "domain": domain,
            "tarih": dt.date.today().isoformat(),
            "degerlendirme": {"skor": 0, "seviye": "Hata", "bulgular": [], "riskler": [str(e)]},
            "dns": {"ips": []},
            "ssl": {"valid": False},
            "rdap": {},
            "tech": {"cloud_signals": []},
            "subdomains": [],
        }

    osint_skor = (osint.get("degerlendirme") or {}).get("skor", 0)
    baslik = ana_sayfa.get("title") or tahmini_ad
    aciklama = ana_sayfa.get("description") or ""
    if not aciklama and birlesik_metin:
        aciklama = birlesik_metin[:280].strip()

    # 4) Alan ve Teknik Detay Çıkarımı (Katalog/Portföy/Radar öncelikli, kelime-sınırlı 10 alan sınıflandırıcı)
    m_low = birlesik_metin.lower()
    katalog_eslesme = None
    if not mevcut_radar and katalog_verisi is not None:
        ad_norm_k = radar.normalize(tahmini_ad)
        for kc in getattr(katalog_verisi, "ENDUSTRIYEL_KATALOG_GENIS", []):
            k_dom = osint_enrich.clean_domain(kc.get("web", ""))
            if (domain and k_dom == domain) or (ad_norm_k and radar.normalize(kc.get("ad", "")) == ad_norm_k):
                katalog_eslesme = kc
                break

    alan_eslesme = ""
    if mevcut_radar:
        tahmini_alan = mevcut_radar.get("alan", "endustriyel-ai")
        alan_eslesme = "Mevcut radar kaydı"
    elif mevcut_portfoy and mevcut_portfoy.get("alan") in radar.ALANLAR:
        tahmini_alan = mevcut_portfoy["alan"]
        alan_eslesme = "Kurumsal portföy kaydı"
    elif katalog_eslesme and katalog_eslesme.get("alan") in radar.ALANLAR:
        tahmini_alan = katalog_eslesme["alan"]
        alan_eslesme = "Endüstriyel Deep-Tech Kataloğu"
    else:
        tahmini_alan, alan_eslesme = _on_alan_tahmin_et(m_low)

    ulke = (mevcut_radar or {}).get("ulke") or _ulke_tahmin_et(domain, birlesik_metin)
    detay = _teknik_detay_cikar(tahmini_alan, birlesik_metin, osint, ulke)

    # Endüstriyel deep-tech kataloğu (katalog_verisi) çapraz zenginleştirme
    if not mevcut_radar and katalog_eslesme:
        if ulke.startswith("Belirsiz") and katalog_eslesme.get("ulke"):
            ulke = katalog_eslesme["ulke"]
        if katalog_eslesme.get("kurulus") and not detay.get("kurulus_yili"):
            detay["kurulus_yili"] = str(katalog_eslesme["kurulus"])
        if katalog_eslesme.get("alt_alan"):
            detay["alt_alan"] = katalog_eslesme["alt_alan"]
        if katalog_eslesme.get("fonlama") and "doğrulanacak" in detay["fon_toplam"].lower():
            detay["fon_toplam"] = katalog_eslesme["fonlama"]
        elif katalog_eslesme.get("fon_usd") and "doğrulanacak" in detay["fon_toplam"].lower():
            amt_k = float(katalog_eslesme["fon_usd"])
            detay["fon_toplam"] = f"${amt_k/1e9:.2f}B" if amt_k >= 1e9 else f"${amt_k/1e6:.1f}M"
        if katalog_eslesme.get("asama") and ("bekliyor" in detay["son_tur"].lower() or "doğrulanacak" in detay["son_tur"].lower()):
            detay["son_tur"] = katalog_eslesme["asama"]
        if katalog_eslesme.get("yatirimcilar") and not detay["yatirimcilar"]:
            detay["yatirimcilar"] = [x.strip() for x in str(katalog_eslesme["yatirimcilar"]).split(",") if x.strip()]
        if katalog_eslesme.get("atex") and detay["atex_iecex"] == "Teyit edilmedi":
            detay["atex_iecex"] = "Var" if "zone" in katalog_eslesme["atex"].lower() or "atex" in katalog_eslesme["atex"].lower() else katalog_eslesme["atex"]
            detay["sertifika_detay"] = katalog_eslesme["atex"]
        if katalog_eslesme.get("mimari") and "teyit edilecek" in detay["deployment"].lower():
            detay["deployment"] = katalog_eslesme["mimari"]
            ml = katalog_eslesme["mimari"].lower()
            if any(x in ml for x in ("on-prem", "lokal", "offline", "air-gap")):
                detay["onprem_var"] = True
            if any(x in ml for x in ("bulut", "cloud", "saas")):
                detay["cloud_var"] = True
        if katalog_eslesme.get("trl"):
            detay["trl"] = katalog_eslesme["trl"]
        if not aciklama and katalog_eslesme.get("neden_uygun"):
            aciklama = katalog_eslesme["neden_uygun"]

    # Atlas Dekarbonizasyon Radarı çapraz zenginleştirme
    try:
        atlas_eslesme = atlas_intel.lookup_company_in_atlas(tahmini_ad, temiz_url)
    except Exception:
        atlas_eslesme = None
    if atlas_eslesme and not mevcut_radar:
        if alan_eslesme == "Varsayılan sınıflandırma" and atlas_eslesme.get("theme"):
            tahmini_alan = "enerji-dekarb"
            alan_eslesme = "Atlas Dekarbonizasyon Radarı"
        if atlas_eslesme.get("total_funding_usd") and (
            not detay["fon_toplam"] or "doğrulanacak" in detay["fon_toplam"].lower()
        ):
            amt = float(atlas_eslesme["total_funding_usd"])
            detay["fon_toplam"] = f"${amt/1e9:.2f}B" if amt >= 1e9 else (f"${amt/1e6:.1f}M" if amt >= 1e6 else f"${round(amt/1e3)}K")
        if atlas_eslesme.get("latest_round") and (
            not detay["son_tur"] or "doğrulanacak" in detay["son_tur"].lower() or "belirtil" in detay["son_tur"].lower()
        ):
            lr_dt = f" ({atlas_eslesme['latest_round_date']})" if atlas_eslesme.get("latest_round_date") else ""
            detay["son_tur"] = f"{atlas_eslesme['latest_round']}{lr_dt}"
        if atlas_eslesme.get("investors") and not detay["yatirimcilar"]:
            detay["yatirimcilar"] = list(atlas_eslesme["investors"])

    # Radarda mevcut kayıt varsa doğrulanmış alanları önceliklendir
    if mevcut_radar:
        saha_mr = mevcut_radar.get("saha") or {}
        mim_mr = mevcut_radar.get("mimari") or {}
        fon_mr = mevcut_radar.get("fon") or {}
        detay["atex_iecex"] = saha_mr.get("atex_iecex") or detay["atex_iecex"]
        detay["sertifika_detay"] = saha_mr.get("sertifika_detay") or detay["sertifika_detay"]
        detay["ip_sicaklik"] = saha_mr.get("ip_sicaklik") or detay["ip_sicaklik"]
        detay["haberlesme"] = saha_mr.get("haberlesme") or detay["haberlesme"]
        detay["deployment"] = mim_mr.get("deployment") or detay["deployment"]
        detay["veri_lokasyonu"] = mim_mr.get("veri_lokasyonu") or detay["veri_lokasyonu"]
        detay["entegrasyonlar"] = mim_mr.get("entegrasyonlar") or detay["entegrasyonlar"]
        detay["fon_toplam"] = fon_mr.get("toplam") or detay["fon_toplam"]
        detay["son_tur"] = fon_mr.get("son_tur") or detay["son_tur"]
        detay["yatirimcilar"] = fon_mr.get("yatirimcilar") or detay["yatirimcilar"]
        detay["alt_alan"] = mevcut_radar.get("alt_alan") or detay["alt_alan"]
        detay["trl"] = mevcut_radar.get("trl") or detay["trl"]
        detay["kurulus_yili"] = str(mevcut_radar.get("kurulus_yili") or detay["kurulus_yili"])
        detay["calisan"] = str(mevcut_radar.get("calisan") or detay["calisan"])
        detay["tr_partner"] = mevcut_radar.get("tr_partner") or detay["tr_partner"]
        detay["fiyat_bilgisi"] = mevcut_radar.get("fiyat_bilgisi") or detay["fiyat_bilgisi"]
        aciklama = mevcut_radar.get("ozet") or aciklama

    if not aciklama and mevcut_portfoy:
        aciklama = f"{mevcut_portfoy.get('ozet', '')} (Portföy Aşaması: {mevcut_portfoy.get('asama', '')})".strip()
    if not aciklama:
        aciklama = f"{tahmini_ad}, {radar.ALAN_ETIKET.get(tahmini_alan, tahmini_alan)} alanında endüstriyel çözüm sunan ({ulke}) teknoloji adayıdır."

    atex_var = detay["atex_iecex"] == "Var"
    ref_say = len(sinyaller.get("rafineri_musteri", []))
    mim_say = len(sinyaller.get("mimari_ot", []))
    guv_say = len(sinyaller.get("guvenlik", []))

    if mevcut_radar and mevcut_radar.get("puanlar"):
        tahmini_puanlar = dict(mevcut_radar["puanlar"])
        tahmini_gerekceler = dict(mevcut_radar.get("puan_gerekceleri") or {})
    else:
        trl_s = str(detay.get("trl") or "").upper()
        bulut_tek = bool(detay["cloud_var"] and not detay["onprem_var"])
        saha_alan_mi = tahmini_alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge")
        tahmini_puanlar = {
            "use_case_uyumu": 5 if (katalog_eslesme and (ref_say >= 1 or detay["onprem_var"])) else (4 if (katalog_eslesme or ref_say >= 1 or mim_say >= 2 or mevcut_portfoy) else 3),
            "referans_kanit": 4 if ref_say >= 2 else (3 if (ref_say == 1 or "TRL 9" in trl_s) else 2),
            "saha_uygunlugu": 5 if atex_var else (4 if (not saha_alan_mi and detay["onprem_var"]) else (2 if (saha_alan_mi and not atex_var) else 3)),
            "veri_guvenligi": 4 if (detay["onprem_var"] and not bulut_tek) else (2 if bulut_tek else 3),
            "olgunluk": 5 if "TRL 9" in trl_s else (4 if ("TRL 8" in trl_s or "TRL 7" in trl_s or (ref_say >= 1 and mim_say >= 1)) else 3),
            "sirket_sagligi": 4 if (osint_skor >= 80 or detay["yatirimcilar"]) else (3 if osint_skor >= 55 else 2),
            "ticari_uygulanabilirlik": 4 if (ulke == "Türkiye" or "raas" in (detay["fiyat_bilgisi"] or "").lower()) else (2 if bulut_tek else 3),
        }
        tahmini_gerekceler = {
            "use_case_uyumu": f"Otomatik taramada {radar.ALAN_ETIKET.get(tahmini_alan)} alanında {ref_say} referans ve {mim_say} OT mimari sinyali yakalandı.",
            "referans_kanit": f"Web/metin taramasında {ref_say} rafineri veya büyük sanayi referans sinyali görüldü.",
            "saha_uygunlugu": f"ATEX/IECEx durumu: {detay['atex_iecex']} ({detay['sertifika_detay']}).",
            "veri_guvenligi": f"Mimari: {detay['deployment']}.",
            "olgunluk": f"TRL tahmini: {detay['trl']}.",
            "sirket_sagligi": f"Flowsint KoçDiligence OSINT ön-skoru: {osint_skor}/100.",
            "ticari_uygulanabilirlik": detay["fiyat_bilgisi"],
        }

    # Kırmızı bayraklar & Açık sorular
    if mevcut_radar:
        bayraklar = [
            ("[KRİTİK] " if b.get("kritik") else "") + b.get("bayrak", "")
            for b in (mevcut_radar.get("kirmizi_bayraklar") or [])
        ]
        doubt_sorular = list(mevcut_radar.get("acik_sorular") or [])
        use_cases = list(mevcut_radar.get("tupras_use_case") or ALAN_USE_CASE_SABLON.get(tahmini_alan, []))
    else:
        bayraklar = []
        if tahmini_alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge") and not atex_var:
            bayraklar.append("[KRİTİK] Web taramasında ATEX / IECEx Zone 1-2 sertifikası doğrulanamadı; proses sahasına giremez.")
        if detay["cloud_var"] and not detay["onprem_var"]:
            bayraklar.append("Çözüm bulut/SaaS ağırlıklı görünüyor; Tüpraş OT verisi için on-prem veya kapalı devre kurulum şart koşulmalı.")
        if ulke not in ("Türkiye", "Belirsiz (İlk görüşmede teyit)") and "teyit" in detay["tr_partner"].lower():
            bayraklar.append("Türkiye yerel entegratör / bakım desteği ilk görüşmede netleştirilmelidir.")

        doubt_sorular = [
            "ATEX / IECEx Zone 1 veya Zone 2 sertifika numarası ve batarya/aksesuar sertifikasyonu resmi olarak paylaşılabiliyor mu?" if tahmini_alan != "ot-siber" else "Sistem üretim OT trafiğine %100 pasif (SPAN/TAP) olarak bağlanıp 0 paket enjeksiyonu garantisi veriyor mu?",
            "Çözüm Tüpraş veri merkezi içinde %100 on-prem / air-gapped çalışabiliyor mu? Dış buluta telemetry gönderiyor mu?",
            "10.000 - 30.000 EUR PoC bütçesi (donanım/lojistik/kurulum dahil) ile dar kapsamlı bir pilot yapılabiliyor mu?",
        ]
        if ref_say == 0:
            doubt_sorular.append("Küresel veya bölgesel bir rafineri / petrokimya tesisinde doğrulanmış referans verisi istenecek.")
        use_cases = list(ALAN_USE_CASE_SABLON.get(tahmini_alan, []))

    # Fincept CVC tahmini + Tüpraş Ventures portföy eşleştirme
    temp_rec = {
        "ad": mevcut_radar["ad"] if mevcut_radar else tahmini_ad,
        "alan": tahmini_alan,
        "ozet": aciklama,
        "alt_alan": detay["alt_alan"],
        "tupras_use_case": use_cases,
        "saha": {"atex_iecex": detay["atex_iecex"]},
        "puanlar": tahmini_puanlar,
        "fon": {"toplam": detay["fon_toplam"], "son_tur": detay["son_tur"], "yatirimcilar": detay["yatirimcilar"]},
        "fiyat_bilgisi": detay["fiyat_bilgisi"],
        "referanslar": [{"musteri": b["anahtar"], "tur": "Referans"} for b in sinyaller.get("rafineri_musteri", [])],
    }
    cvc_sinif = (
        (mevcut_radar.get("fincept") or {}).get("yatirimci_sinif")
        if mevcut_radar and (mevcut_radar.get("fincept") or {}).get("yatirimci_sinif")
        else fincept_intel.yatirimci_siniflandir(detay["yatirimcilar"], temp_rec["referanslar"])
    )
    if mevcut_radar and (mevcut_radar.get("fincept") or {}).get("tupras_ventures"):
        tv_cvc = dict(mevcut_radar["fincept"]["tupras_ventures"])
    else:
        tv_cvc = fincept_intel.tupras_ventures_cvc_hesapla(temp_rec, cvc_sinif)
    portfoy_eslesme = tv_cvc.get("portfoy_eslesme") or fincept_intel.ventures_portfoy_eslestir(
        tahmini_alan, temp_rec["ad"], f"{aciklama} {birlesik_metin[:3000]}"
    )
    tv_cvc["portfoy_eslesme"] = portfoy_eslesme

    poc_skor_val = radar.skor_hesapla(tahmini_puanlar)
    bayrak_objs = [{"bayrak": x.replace("[KRİTİK]", "").strip(), "kritik": "[KRİTİK]" in x} for x in bayraklar]
    oneri_val = radar.oneri_hesapla(poc_skor_val, bayrak_objs)

    uzman_yorumu = (
        mevcut_radar.get("uzman_yorumu")
        if mevcut_radar and mevcut_radar.get("uzman_yorumu")
        else uzman_yorumu_uret(
            ad=tahmini_ad,
            alan=tahmini_alan,
            skor=poc_skor_val,
            oneri=oneri_val,
            cvc_skor=tv_cvc.get("cvc_skor", 60.0),
            cvc_karar=tv_cvc.get("karar", ""),
            saha={"atex_iecex": detay["atex_iecex"], "sertifika_detay": detay["sertifika_detay"]},
            mimari={"deployment": detay["deployment"], "entegrasyonlar": detay["entegrasyonlar"]},
            fon={"toplam": detay["fon_toplam"], "son_tur": detay["son_tur"], "yatirimcilar": detay["yatirimcilar"]},
            ic_eslesmeler=ic_eslesmeler,
            osint_skor=osint_skor,
        )
    )

    bugun_iso = dt.date.today().isoformat()
    if mevcut_radar and mevcut_radar.get("kaynaklar"):
        oto_kaynaklar = list(mevcut_radar["kaynaklar"])
    else:
        oto_kaynaklar = []
        for s_pg in cekilen_sayfalar:
            if s_pg.get("ok"):
                oto_kaynaklar.append({
                    "url": s_pg["url"],
                    "baslik": (s_pg.get("title") or f"{tahmini_ad} Resmi Sayfa")[:90],
                    "tier": 1,
                    "tarih": bugun_iso,
                })
        if not oto_kaynaklar:
            oto_kaynaklar.append({
                "url": temiz_url,
                "baslik": f"{tahmini_ad} Resmi Web Sitesi",
                "tier": 1,
                "tarih": bugun_iso,
            })
        oto_kaynaklar.append({
            "url": f"https://rdap.org/domain/{domain}",
            "baslik": f"{domain} RDAP Domain Sicil Kaydı",
            "tier": 1,
            "tarih": bugun_iso,
        })
        oto_kaynaklar.append({
            "url": f"https://crt.sh/?q={domain}",
            "baslik": f"{domain} SSL/TLS Sertifika Şeffaflığı (crt.sh)",
            "tier": 2,
            "tarih": bugun_iso,
        })

    # Alan bazlı kanıt etiketleri (Source-Driven şeffaflık)
    def _kanit(tur: str, kanit_metni: str, kaynak_url: str = "", alinti: str = "") -> dict:
        etiketler = {
            "site": "🔗 Siteden",
            "osint": "🛡️ OSINT",
            "hafiza": "📁 Hafıza",
            "tahmin": "🧮 Tahmin",
        }
        varsayilan_url = (
            f"https://rdap.org/domain/{domain}"
            if tur == "osint"
            else ("radar.json / portfoy.csv" if tur == "hafiza" else (temiz_url if tur == "site" else ""))
        )
        return {
            "tur": tur,
            "etiket": etiketler.get(tur, "🧮 Tahmin"),
            "kanit": kanit_metni,
            "kaynak_url": kaynak_url or varsayilan_url,
            "alinti": alinti or kanit_metni,
        }

    alan_kanitlari = {}
    if mevcut_radar:
        for ak in ("alan", "ulke", "atex_iecex", "deployment", "trl", "sertifika_detay", "fon_toplam", "fiyat_bilgisi"):
            alan_kanitlari[ak] = _kanit("hafiza", f"Mevcut radar kaydından yüklendi ({mevcut_radar.get('tarama_tarihi', '')})")
    else:
        alan_kanitlari["alan"] = _kanit(
            "hafiza" if mevcut_portfoy else ("site" if alan_eslesme != "Varsayılan sınıflandırma" else "tahmin"),
            alan_eslesme,
        )
        tld_hit = any(domain.lower().endswith(t) for t in TLD_ULKE_HARITASI)
        if ulke.startswith("Belirsiz"):
            alan_kanitlari["ulke"] = _kanit("tahmin", "Domain uzantısında ve metinde ülke bilgisi bulunamadı")
        elif tld_hit:
            alan_kanitlari["ulke"] = _kanit("osint", f"Ülke alan adı uzantısından çözümlendi ({domain})")
        else:
            alan_kanitlari["ulke"] = _kanit("site", f"Sayfa/metin içeriğinden ülke yakalandı: {ulke}")

        if atex_var:
            alan_kanitlari["atex_iecex"] = _kanit("site", f"Metinde Ex sertifika ifadesi bulundu: {detay['sertifika_detay']}")
            alan_kanitlari["sertifika_detay"] = alan_kanitlari["atex_iecex"]
        elif detay["atex_iecex"] == "Gerekmez":
            alan_kanitlari["atex_iecex"] = _kanit("tahmin", "Yazılım/siber kategorisi — saha Ex sertifikası gerekmez")
            alan_kanitlari["sertifika_detay"] = alan_kanitlari["atex_iecex"]
        else:
            alan_kanitlari["atex_iecex"] = _kanit("tahmin", "Web metninde açık ATEX/IECEx ibaresi bulunamadı")
            alan_kanitlari["sertifika_detay"] = alan_kanitlari["atex_iecex"]

        if detay["onprem_var"] or detay["cloud_var"]:
            alan_kanitlari["deployment"] = _kanit("site", f"Metindeki mimari sinyalleri: {detay['deployment']}")
        else:
            alan_kanitlari["deployment"] = _kanit("tahmin", "Metinde on-prem/cloud dağılımı belirtilmemiş")

        if atlas_eslesme and atlas_eslesme.get("total_funding_usd"):
            alan_kanitlari["fon_toplam"] = _kanit("hafiza", f"Atlas Fonlama Radarı: {detay['fon_toplam']} ({detay['son_tur']})")
        elif detay["fon_toplam"] != "Açık kaynakta doğrulanacak":
            alan_kanitlari["fon_toplam"] = _kanit("site", f"Metinden yakalanan fon tutarı: {detay['fon_toplam']}")
        else:
            alan_kanitlari["fon_toplam"] = _kanit("tahmin", "Kamuya açık finansman tutarı bulunamadı")

        if "sinyali var" in detay["fiyat_bilgisi"].lower():
            alan_kanitlari["fiyat_bilgisi"] = _kanit("site", "Metinde abonelik/RaaS veya fiyat sinyali yakalandı")
        else:
            alan_kanitlari["fiyat_bilgisi"] = _kanit("tahmin", "Web sitesinde fiyat bilgisi yok; Tüpraş PoC tavanı varsayıldı")

        alan_kanitlari["trl"] = _kanit(
            "site" if (detay["onprem_var"] or detay["fon_toplam"] != "Açık kaynakta doğrulanacak") else "tahmin",
            f"Hazırlık düzeyi sinyallerden çıkarıldı: {detay['trl']}",
        )

    # Tespit edilen bilgi boşlukları (görüşmede teyit edilecekler)
    eksik_bilgiler = []
    if tahmini_alan in ("robotik-drone", "ndt-muayene", "iiot-sensor", "gomulu-edge", "enerji-dekarb") and not atex_var:
        eksik_bilgiler.append("Resmi ATEX / IECEx sertifika numarası ve Zone sınıfı teyit edilmedi.")
    if not detay["onprem_var"]:
        eksik_bilgiler.append("Tüpraş içi %100 on-prem / air-gapped (dış bulutsuz) kurulum desteği teyit edilmedi.")
    if ref_say == 0:
        eksik_bilgiler.append("Rafineri veya petrokimya sektöründe doğrulanmış referans müşteri bulunamadı.")
    if detay["fon_toplam"] == "Açık kaynakta doğrulanacak":
        eksik_bilgiler.append("Toplam fonlama tutarı ve şirket finansal ömrü (runway) açık kaynakta doğrulanmadı.")
    if not any(w in m_low for w in ("raas", "eur", "usd", "$", "€")):
        eksik_bilgiler.append("10.000 – 30.000 EUR PoC bütçe aralığına uygun lisans/pilot fiyatı teyit edilmedi.")
    if "teyit" in (detay["tr_partner"] or "").lower():
        eksik_bilgiler.append("Türkiye içi saha destek ve yerel entegratör kapasitesi doğrulanmadı.")

    if not mevcut_radar or not mevcut_radar.get("uzman_yorumu"):
        uzman_yorumu = uzman_yorumu_uret(
            ad=tahmini_ad,
            alan=tahmini_alan,
            skor=poc_skor_val,
            oneri=oneri_val,
            cvc_skor=tv_cvc.get("cvc_skor", 60.0),
            cvc_karar=tv_cvc.get("karar", ""),
            saha={"atex_iecex": detay["atex_iecex"], "sertifika_detay": detay["sertifika_detay"]},
            mimari={"deployment": detay["deployment"], "entegrasyonlar": detay["entegrasyonlar"]},
            fon={"toplam": detay["fon_toplam"], "son_tur": detay["son_tur"], "yatirimcilar": detay["yatirimcilar"]},
            ic_eslesmeler=ic_eslesmeler,
            osint_skor=osint_skor,
            puanlar=tahmini_puanlar,
            alan_kanitlari=alan_kanitlari,
        )

    # Mercek 2 (Tüpraş Ventures CVC) sinyalleri, eksikleri, dış yatırım linkleri ve IC görüşü
    v_sinyaller: dict[str, list[dict]] = {}
    v_toplam_sinyal = 0
    for kat, kaliplar in VENTURES_SINYAL_KALIPLARI.items():
        bul_v = cumle_baglami_bul(birlesik_metin, kaliplar, limit=5)
        v_sinyaller[kat] = bul_v
        v_toplam_sinyal += len(bul_v)

    v_notlari = (mevcut_radar or {}).get("ventures_notlari") or {}
    v_eksikler = []
    if detay["fon_toplam"] == "Açık kaynakta doğrulanacak" or "bekliyor" in (detay["son_tur"] or "").lower():
        v_eksikler.append("Son yatırım turu, toplam fonlama ve cap table (ortaklık yapısı) doğrulanmadı.")
    if not v_notlari.get("degerleme_bilet"):
        v_eksikler.append("Güncel pre-money değerleme, hedef bilet büyüklüğü ve minimum 18 ay nakit pisti (runway) teyit edilmedi.")
    if not (cvc_sinif.get("tier_a") or cvc_sinif.get("tier_b")):
        v_eksikler.append("Tier-A enerji veya Tier-B endüstriyel/Emerald eş-yatırımcı sendikasyonu henüz doğrulanmadı.")
    if not v_sinyaller.get("is_modeli_arr") and not v_notlari.get("gelir_arr"):
        v_eksikler.append("Yıllık tekrarlayan gelir (ARR), brüt marj ve kurumsal sözleşme çekişi (traction) görüşmede sorulmalı.")
    if not v_sinyaller.get("ip_moat"):
        v_eksikler.append("Çekirdek patent ailesi, FTO (Freedom to Operate) ve üniversite spin-off lisans sahipliği teyit edilmedi.")

    v_dis_linkler = [
        {"etiket": "Crunchbase", "url": f"https://www.crunchbase.com/textsearch?q={q_ad}", "aciklama": "Yatırım turları ve yatırımcı listesi"},
        {"etiket": "Dealroom", "url": f"https://app.dealroom.co/search?q={q_ad}", "aciklama": "Avrupa/Küresel büyüme ve fon geçmişi"},
        {"etiket": "SEC EDGAR Form D", "url": f"https://efts.sec.gov/LATEST/search-index?q={q_ad}", "aciklama": "ABD özel plasman bildirimleri"},
        {"etiket": "Google Patents", "url": f"https://patents.google.com/?assignee={q_ad}", "aciklama": "Patent portföyü & IP moat"},
        {"etiket": "Espacenet (EPO)", "url": f"https://worldwide.espacenet.com/patent/search?q=pa%3D%22{q_ad}%22", "aciklama": "Avrupa Patent Ofisi kayıtları"},
        {"etiket": "LinkedIn Şirket", "url": f"https://www.linkedin.com/search/results/companies/?keywords={q_ad}", "aciklama": "Kurucu ekip ve çalışan büyümesi"},
    ]

    # Kanıt güven oranı
    v_kanit_say = sum(1 for v in alan_kanitlari.values() if isinstance(v, dict) and v.get("tur") in ("site", "osint", "hafiza"))
    v_oran = v_kanit_say / max(1, len(alan_kanitlari))
    v_kanit_guven = (
        f"Yüksek ({v_kanit_say}/{len(alan_kanitlari)} alan kanıtlı)"
        if v_oran >= 0.7
        else (f"Orta ({v_kanit_say}/{len(alan_kanitlari)} alan kanıtlı)" if v_oran >= 0.4 else f"Düşük ({v_kanit_say}/{len(alan_kanitlari)} alan kanıtlı)")
    )

    ventures_uzman_yorumu = (
        mevcut_radar.get("ventures_uzman_yorumu")
        if mevcut_radar and mevcut_radar.get("ventures_uzman_yorumu")
        else ventures_uzman_yorumu_uret(
            ad=temp_rec["ad"],
            alan=tahmini_alan,
            tv_cvc=tv_cvc,
            cvc_sinif=cvc_sinif,
            portfoy_eslesme=portfoy_eslesme,
            fon=temp_rec["fon"],
            ventures_notlari=v_notlari,
            kirmizi_bayraklar=bayrak_objs,
            osint_skor=osint_skor,
            kanit_guveni=v_kanit_guven,
        )
    )

    atlas_turlar = ((atlas_eslesme or {}).get("rounds") or [])[:5]
    ventures_analiz = {
        "sinyaller": v_sinyaller,
        "toplam_sinyal": v_toplam_sinyal,
        "cvc_sinif": cvc_sinif,
        "tupras_ventures": tv_cvc,
        "portfoy_eslesme": portfoy_eslesme,
        "eksik_bilgiler": v_eksikler[:5],
        "dis_arastirma_linkleri": v_dis_linkler,
        "uzman_yorumu": ventures_uzman_yorumu,
        "atlas_turlar": atlas_turlar,
    }

    prefill = {
        "ad": mevcut_radar["ad"] if mevcut_radar else tahmini_ad,
        "web": mevcut_radar["web"] if mevcut_radar else temiz_url,
        "alan": tahmini_alan,
        "karar_durumu": (mevcut_radar or {}).get("karar_durumu") or ("Kısa Liste" if poc_skor_val >= 75 else "Aday"),
        "ulke": ulke,
        "alt_alan": detay["alt_alan"],
        "trl": detay["trl"],
        "kurulus_yili": detay["kurulus_yili"],
        "calisan": detay["calisan"],
        "ozet": aciklama,
        "tupras_use_case": use_cases,
        "atex_iecex": detay["atex_iecex"],
        "sertifika_detay": detay["sertifika_detay"],
        "ip_sicaklik": detay["ip_sicaklik"],
        "haberlesme": detay["haberlesme"],
        "deployment": detay["deployment"],
        "veri_lokasyonu": detay["veri_lokasyonu"],
        "entegrasyonlar": detay["entegrasyonlar"],
        "fon_toplam": detay["fon_toplam"],
        "son_tur": detay["son_tur"],
        "yatirimcilar": detay["yatirimcilar"],
        "tr_partner": detay["tr_partner"],
        "fiyat_bilgisi": detay["fiyat_bilgisi"],
        "kirmizi_bayraklar": bayraklar,
        "acik_sorular": doubt_sorular,
        "puanlar": tahmini_puanlar,
        "puan_gerekceleri": tahmini_gerekceler,
        "cvc_puanlar": tv_cvc.get("kriter_puanlari", {}),
        "cvc_gerekceler": tv_cvc.get("kriter_gerekceleri", {}),
        "ventures_notlari": v_notlari,
        "kaynaklar": oto_kaynaklar,
        "guven": (mevcut_radar or {}).get("guven") or ("Yüksek" if ok_count_hint(cekilen_sayfalar) >= 2 and toplam_sinyal >= 3 else "Orta"),
        "notlar": (mevcut_radar or {}).get("notlar") or "",
    }

    return {
        "lens": lens_modu,
        "ad": prefill["ad"],
        "url": prefill["web"],
        "domain": domain,
        "baslik": baslik,
        "aciklama": aciklama,
        "tahmini_alan": tahmini_alan,
        "atex_tahmin": detay["atex_iecex"],
        "cekilen_sayfalar": [
            {"url": s["url"], "status": s["status"], "ok": s["ok"], "error": s.get("error", "")}
            for s in cekilen_sayfalar
        ],
        "toplam_sinyal": toplam_sinyal,
        "sinyaller": sinyaller,
        "osint": osint,
        "tahmini_puanlar": tahmini_puanlar,
        "doubt_sorular": doubt_sorular,
        "ic_eslesmeler": ic_eslesmeler,
        "ilgili_aksiyonlar": ilgili_aksiyonlar,
        "engellenen_uyari": engellenen_uyari,
        "alan_kanitlari": alan_kanitlari,
        "eksik_bilgiler": eksik_bilgiler,
        "pdf_belgeler": pdf_belgeler,
        "dis_arastirma_linkleri": dis_arastirma_linkleri,
        "atlas_eslesme": atlas_eslesme,
        "prefill": prefill,
        "uzman_yorumu": uzman_yorumu,
        "ventures_analiz": ventures_analiz,
    }


def ok_count_hint(pages: list) -> int:
    return sum(1 for p in pages if p.get("ok"))


def cvc_manuel_hesapla(base_cvc: dict, manuel_puanlar: dict | None, gerekceler: dict | None = None) -> dict:
    """Fincept tabanlı 5 CVC kriterini kullanıcının Stüdyo slider'ları ve gerekçeleri ile günceller."""
    sonuc = dict(base_cvc)
    p = dict(sonuc.get("kriter_puanlari") or {})
    if manuel_puanlar:
        for k in (
            "asama_degerleme_uyumu",
            "stratejik_sinerji",
            "sendikasyon_kalitesi",
            "teknolojik_hendek_moat",
            "cikis_exit_potansiyeli",
        ):
            if k in manuel_puanlar:
                try:
                    p[k] = max(1, min(5, int(manuel_puanlar[k])))
                except Exception:
                    pass
    cvc_skor = round(
        (
            p.get("asama_degerleme_uyumu", 3) * 25
            + p.get("stratejik_sinerji", 3) * 25
            + p.get("sendikasyon_kalitesi", 3) * 20
            + p.get("teknolojik_hendek_moat", 3) * 15
            + p.get("cikis_exit_potansiyeli", 3) * 15
        )
        / 5.0,
        1,
    )
    sonuc["kriter_puanlari"] = p
    sonuc["cvc_skor"] = cvc_skor
    if isinstance(gerekceler, dict):
        temiz_ger = {
            k: str(v).strip()
            for k, v in gerekceler.items()
            if k in CVC_KRITER_AD and v is not None and str(v).strip()
        }
        if temiz_ger:
            mevcut_g = dict(sonuc.get("kriter_gerekceleri") or {})
            mevcut_g.update(temiz_ger)
            sonuc["kriter_gerekceleri"] = mevcut_g
    p_stage = p.get("asama_degerleme_uyumu", 3)
    if p_stage <= 1:
        sonuc["karar"] = "🏢 Yatırım İçin Geç (Sadece PoC / Tedarikçi)"
    elif cvc_skor >= 80 and p_stage >= 4:
        sonuc["karar"] = "🎯 Doğrudan Yatırım Adayı (Tüpraş Ventures IC Gündemi)"
    elif cvc_skor >= 68:
        sonuc["karar"] = "👀 Stratejik İzleme / Follow-on Adayı"
    else:
        sonuc["karar"] = "⏸️ Yatırıma Uygun Değil"
    return sonuc


def portfoy_csv_yaz(satirlar: list[dict]):
    with STORAGE_LOCK:
        radar.PORTFOY.parent.mkdir(parents=True, exist_ok=True)
        gecici = radar.PORTFOY.with_suffix(".csv.tmp")
        with gecici.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=PORTFOY_KOLONLAR, delimiter=";")
            writer.writeheader()
            for row in satirlar:
                writer.writerow({k: (row.get(k) or "").strip() for k in PORTFOY_KOLONLAR})
        os.replace(gecici, radar.PORTFOY)


_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1", "[::1]"}


def _yerel_origin_mi(origin_veya_ref: str) -> str:
    if not origin_veya_ref:
        return ""
    try:
        p = urllib.parse.urlparse(origin_veya_ref)
        if p.scheme in ("http", "https") and (p.hostname or "").lower() in ("127.0.0.1", "localhost", "::1"):
            return f"{p.scheme}://{p.netloc}"
    except Exception:
        pass
    return ""


class RadarHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args):
        # Konsol gürültüsünü temiz tut
        sys.stderr.write(f"[WebApp] {self.address_string()} - {format % args}\n")

    def _istek_yetkili_mi(self, is_post: bool = False) -> bool:
        host_hdr = (self.headers.get("Host") or "").strip().lower()
        if host_hdr:
            host_only = host_hdr.rsplit(":", 1)[0] if not host_hdr.startswith("[") else host_hdr.split("]", 1)[0] + "]"
            if host_only not in _LOCAL_HOSTS:
                self._send_json(403, {"ok": False, "error": f"Yetkisiz Host başlığı: {host_only}"})
                return False
        token_hdr = (self.headers.get("X-Radar-Token") or "").strip()
        if token_hdr and token_hdr != SESSION_TOKEN:
            self._send_json(403, {"ok": False, "error": "Geçersiz X-Radar-Token başlığı"})
            return False
        if is_post:
            origin = (self.headers.get("Origin") or "").strip()
            referer = (self.headers.get("Referer") or "").strip()
            if origin and not _yerel_origin_mi(origin):
                self._send_json(403, {"ok": False, "error": f"Dış origin üzerinden POST engellendi: {origin}"})
                return False
            if not origin and referer and not _yerel_origin_mi(referer):
                self._send_json(403, {"ok": False, "error": f"Dış referer üzerinden POST engellendi: {referer}"})
                return False
            if not origin and not referer and token_hdr != SESSION_TOKEN:
                self._send_json(
                    403,
                    {"ok": False, "error": "POST isteği için yerel Origin/Referer veya X-Radar-Token zorunludur"},
                )
                return False
        return True

    def _send_bytes(self, status: int, content_type: str, data: bytes, extra_headers: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(
            payload,
            ensure_ascii=False,
            default=lambda o: sorted(list(o)) if isinstance(o, set) else str(o),
        ).encode("utf-8")
        self._send_bytes(status, "application/json; charset=utf-8", body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(min(length, 2_000_000))
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(HTTPStatus.NO_CONTENT)
        izinli = _yerel_origin_mi(self.headers.get("Origin") or "")
        if izinli:
            self.send_header("Access-Control-Allow-Origin", izinli)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Radar-Token")
        self.end_headers()

    def _zengin_radar_kayitlari(self, portfoy: list | None = None, osint: dict | None = None) -> tuple[ dict, dict ]:
        db = radar.db_yukle()
        osint_map = osint if osint is not None else osint_hepsini_yukle()
        portfoy_list = portfoy if portfoy is not None else radar.portfoy_yukle()
        kayitlar = db.get("kayitlar", {})
        for slug_k, rec in kayitlar.items():
            if not rec.get("karar_durumu") or rec.get("karar_durumu") not in KARAR_DURUMLARI:
                rec["karar_durumu"] = "Kısa Liste" if (rec.get("skor") or 0) >= 75 else "İnceleniyor"
            if not isinstance(rec.get("gecmis"), list) or not rec["gecmis"]:
                tv_g = ((rec.get("fincept") or {}).get("tupras_ventures")) or {}
                rec["gecmis"] = [
                    {
                        "tarih": rec.get("tarama_tarihi") or dt.date.today().isoformat(),
                        "skor": rec.get("skor", 0),
                        "cvc_skor": tv_g.get("cvc_skor", 60.0),
                        "oneri": rec.get("oneri", ""),
                        "karar_durumu": rec["karar_durumu"],
                        "ozet": f"İlk kayıt — PoC {rec.get('skor', 0)}/100 ({rec.get('oneri', '')})",
                    }
                ]
            if not rec.get("uzman_yorumu") or not rec["uzman_yorumu"].get("karar_etiketi"):
                tv = ((rec.get("fincept") or {}).get("tupras_ventures")) or {}
                os_rec = osint_map.get(slug_k) or {}
                os_sk = (os_rec.get("degerlendirme") or {}).get("skor")
                yeni_yorum = uzman_yorumu_uret(
                    ad=rec.get("ad", slug_k),
                    alan=rec.get("alan", "ai-analitik"),
                    skor=rec.get("skor", 0),
                    oneri=rec.get("oneri", ""),
                    cvc_skor=tv.get("cvc_skor", 60.0),
                    cvc_karar=tv.get("karar", ""),
                    saha=rec.get("saha") or {},
                    mimari=rec.get("mimari") or {},
                    fon=rec.get("fon") or {},
                    ic_eslesmeler=[],
                    portfoy_list=portfoy_list,
                    osint_skor=os_sk,
                    puanlar=rec.get("puanlar") or {},
                    alan_kanitlari=rec.get("alan_kanitlari") or {},
                )
                if isinstance(rec.get("uzman_yorumu"), dict):
                    merged = dict(yeni_yorum)
                    merged.update({k: v for k, v in rec["uzman_yorumu"].items() if v})
                    rec["uzman_yorumu"] = merged
                else:
                    rec["uzman_yorumu"] = yeni_yorum
        return kayitlar, osint_map

    def do_GET(self):
        if not self._istek_yetkili_mi(is_post=False):
            return
        parsed = urllib.parse.urlparse(self.path)
        yol = parsed.path

        statik_harita = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/index.html": ("index.html", "text/html; charset=utf-8"),
            "/radar": ("radar.html", "text/html; charset=utf-8"),
            "/radar.html": ("radar.html", "text/html; charset=utf-8"),
            "/takip": ("takip.html", "text/html; charset=utf-8"),
            "/takip.html": ("takip.html", "text/html; charset=utf-8"),
            "/kesif": ("kesif.html", "text/html; charset=utf-8"),
            "/kesif.html": ("kesif.html", "text/html; charset=utf-8"),
            "/atlas": ("atlas.html", "text/html; charset=utf-8"),
            "/atlas.html": ("atlas.html", "text/html; charset=utf-8"),
            "/styles.css": ("styles.css", "text/css; charset=utf-8"),
            "/common.js": ("common.js", "application/javascript; charset=utf-8"),
        }
        if yol in statik_harita:
            dosya_adi, ctype = statik_harita[yol]
            dosya = WEB_DIR / dosya_adi
            if not dosya.exists():
                self._send_json(404, {"ok": False, "error": f"web/{dosya_adi} bulunamadı"})
                return
            icerik = dosya.read_bytes()
            if dosya_adi.endswith(".html"):
                enjekte = (
                    f'<script>window.__RADAR_TOKEN__="{SESSION_TOKEN}";'
                    "(function(){const _f=window.fetch;if(_f&&!window.__rfWrapped){window.__rfWrapped=true;"
                    "window.fetch=function(u,o){o=Object.assign({},o||{});"
                    "const h=new Headers(o.headers||{});"
                    "if(!h.has('X-Radar-Token'))h.set('X-Radar-Token',window.__RADAR_TOKEN__);"
                    "o.headers=h;return _f.call(this,u,o);};}})();</script></head>"
                ).encode("utf-8")
                icerik = icerik.replace(b"</head>", enjekte, 1)
            self._send_bytes(200, ctype, icerik)
            return

        if yol == "/api/atlas":
            try:
                qs = urllib.parse.parse_qs(parsed.query)
                prof = (qs.get("profile") or ["team"])[0]
                view = atlas_intel.get_atlas_view(profile=prof)
                radar_db = radar.db_yukle().get("kayitlar", {})
                radar_domains = {
                    osint_enrich.clean_domain(r.get("web") or ""): {"slug": sk, "ad": r.get("ad"), "skor": r.get("skor"), "oneri": r.get("oneri")}
                    for sk, r in radar_db.items()
                    if r.get("web")
                }
                radar_names = {radar.normalize(r.get("ad", "")): sk for sk, r in radar_db.items()}
                portfoy_names = {radar.normalize(p.get("ad", "")): p.get("asama", "") for p in radar.portfoy_yukle()}
                self._send_json(
                    200,
                    {
                        "ok": True,
                        **view,
                        "signal_types": atlas_intel.SIGNAL_TYPES,
                        "radar_domains": radar_domains,
                        "radar_names": radar_names,
                        "portfoy_names": portfoy_names,
                    },
                )
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol == "/api/atlas/export":
            try:
                qs = urllib.parse.parse_qs(parsed.query)
                prof = "public" if (qs.get("profile") or ["team"])[0].lower() == "public" else "team"
                html_str = atlas_intel.export_standalone_html(profile=prof)
                fname = f"atlas_radar_{prof}_{dt.date.today().isoformat()}.html"
                self._send_bytes(
                    200,
                    "text/html; charset=utf-8",
                    html_str.encode("utf-8"),
                    {"Content-Disposition": f'attachment; filename="{fname}"'},
                )
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol == "/api/kesif/oturumlar":
            self._send_json(
                200,
                {
                    "ok": True,
                    "oturumlar": veritabani.oturumlari_listele(25),
                    "son_oturum": veritabani.son_oturum_getir(),
                },
            )
            return

        if yol.startswith("/api/kesif/oturum/"):
            ot_id = urllib.parse.unquote(yol[len("/api/kesif/oturum/"):]).strip()
            ot = veritabani.oturum_getir(ot_id)
            if not ot:
                self._send_json(404, {"ok": False, "error": "Keşif oturumu bulunamadı."})
                return
            self._send_json(200, {"ok": True, "oturum": ot})
            return

        if yol == "/api/studyo/taslak":
            qs = urllib.parse.parse_qs(parsed.query)
            t_id = (qs.get("id") or ["aktif"])[0].strip() or "aktif"
            self._send_json(
                200,
                {
                    "ok": True,
                    "taslak": veritabani.taslak_getir(t_id),
                    "taslaklar": veritabani.taslaklari_listele(8),
                },
            )
            return

        if yol == "/api/veritabani/durum":
            self._send_json(200, {"ok": True, **veritabani.db_durum_ozeti(radar, kesif)})
            return

        if yol == "/api/kesif/havuz":
            h = kesif.havuz_yukle()["adaylar"]
            radar_db = radar.db_yukle().get("kayitlar", {})
            radar_domainler = {osint_enrich.clean_domain(r.get("web") or ""): r.get("ad") for r in radar_db.values()}
            hafif = []
            for anahtar, a in h.items():
                kopya = {k: v for k, v in a.items() if k != "scout"}
                kopya["id"] = anahtar
                kopya["radarda"] = radar_domainler.get(anahtar)
                hafif.append(kopya)
            hafif.sort(key=lambda a: (a.get("on_skor") or -1), reverse=True)
            kuyruk = kesif.kuyruk_yukle()["gorevler"]
            radar_slugs = set(radar_db.keys())
            for g in kuyruk:
                g["radarda"] = radar.slugify(g.get("ad", "")) in radar_slugs
            kategoriler = [
                {"kod": r["kod"], "baslik": r["baslik"], "alan": r["alan"], "saha_ipucu": r["saha_ipucu"]}
                for r in kesif.BAGLAM_KURAL_SETI
            ]
            self._send_json(
                200,
                {
                    "ok": True,
                    "adaylar": hafif,
                    "kuyruk": kuyruk,
                    "kaynaklar": kesif.kaynaklari_yukle(),
                    "periyodik": kesif.periyodik_durum_yukle(),
                    "kategoriler": kategoriler,
                },
            )
            return

        if yol.startswith("/api/kesif/aday/"):
            anahtar = urllib.parse.unquote(yol.rsplit("/", 1)[-1])
            a = kesif.havuz_aday(anahtar)
            if not a or not a.get("scout"):
                self._send_json(404, {"ok": False, "error": "Aday bulunamadı veya tarama tamamlanmadı."})
                return
            self._send_json(200, {"ok": True, "scout": a["scout"]})
            return

        if yol == "/api/radar":
            try:
                kayitlar, osint = self._zengin_radar_kayitlari()
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "radar": kayitlar,
                        "osint": osint,
                        "alanlar": radar.ALAN_ETIKET,
                        "kriterler": radar.KRITER_AD,
                        "agirliklar": radar.AGIRLIKLAR,
                        "atex_degerler": sorted(list(radar.ATEX_DEGERLER)),
                        "karar_durumlari": list(KARAR_DURUMLARI),
                        "csv_dosya": son_csv_bul(),
                        "sunucu_saati": dt.datetime.now().isoformat(timespec="seconds"),
                    },
                )
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol == "/api/takip":
            try:
                portfoy = radar.portfoy_yukle()
                takip = takip_yukle()
                try:
                    cvc_adaylari = fincept_intel.portfoydeki_cvc_adaylarini_tara()
                except Exception:
                    cvc_adaylari = []
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "portfoy": portfoy,
                        "takip": takip,
                        "alanlar": radar.ALAN_ETIKET,
                        "tupras_ventures_portfoy": fincept_intel.TUPRAS_VENTURES_PORTFOY,
                        "portfoy_cvc_adaylari": cvc_adaylari,
                        "sunucu_saati": dt.datetime.now().isoformat(timespec="seconds"),
                    },
                )
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol == "/api/state":
            try:
                portfoy = radar.portfoy_yukle()
                takip = takip_yukle()
                osint = osint_hepsini_yukle()
                kayitlar, _ = self._zengin_radar_kayitlari(portfoy=portfoy, osint=osint)
                try:
                    cvc_adaylari = fincept_intel.portfoydeki_cvc_adaylarini_tara()
                except Exception:
                    cvc_adaylari = []
                payload = {
                    "ok": True,
                    "radar": kayitlar,
                    "portfoy": portfoy,
                    "takip": takip,
                    "osint": osint,
                    "alanlar": radar.ALAN_ETIKET,
                    "kriterler": radar.KRITER_AD,
                    "agirliklar": radar.AGIRLIKLAR,
                    "atex_degerler": sorted(list(radar.ATEX_DEGERLER)),
                    "karar_durumlari": list(KARAR_DURUMLARI),
                    "tupras_ventures_portfoy": fincept_intel.TUPRAS_VENTURES_PORTFOY,
                    "portfoy_cvc_adaylari": cvc_adaylari,
                    "csv_dosya": son_csv_bul(),
                    "sunucu_saati": dt.datetime.now().isoformat(timespec="seconds"),
                }
                self._send_json(200, payload)
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol == "/api/download/csv":
            try:
                qs = urllib.parse.parse_qs(parsed.query)
                slugs_raw = (qs.get("slugs") or [""])[0]
                slug_list = [s.strip() for s in slugs_raw.split(",") if s.strip()] if slugs_raw else None
                kayitlar, _ = self._zengin_radar_kayitlari()
                csv_bytes = radar_csv_uret(kayitlar, slug_list)
                bugun_s = dt.date.today().isoformat()
                if slug_list:
                    csv_name = f"radar_secilenler_{len(slug_list)}_{bugun_s}.csv"
                else:
                    csv_name = f"radar_{bugun_s}.csv"
                self._send_bytes(
                    200,
                    "text/csv; charset=utf-8",
                    csv_bytes,
                    {"Content-Disposition": f'attachment; filename="{csv_name}"'},
                )
            except Exception as e:
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if yol.startswith("/api/onepager/"):
            slug = radar.slugify(urllib.parse.unquote(yol[len("/api/onepager/"):]))
            op_file = KOK / "raporlar" / "onepager" / f"{slug}.md"
            osint_file = KOK / "raporlar" / "osint" / f"{slug}_osint.md"
            self._send_json(
                200,
                {
                    "ok": True,
                    "slug": slug,
                    "onepager_md": op_file.read_text(encoding="utf-8") if op_file.exists() else "",
                    "osint_md": osint_file.read_text(encoding="utf-8") if osint_file.exists() else "",
                },
            )
            return

        self._send_json(404, {"ok": False, "error": f"Bilinmeyen uç nokta: {yol}"})

    def do_POST(self):
        if not self._istek_yetkili_mi(is_post=True):
            return
        parsed = urllib.parse.urlparse(self.path)
        yol = parsed.path

        try:
            body = self._read_json()
        except Exception as e:
            self._send_json(400, {"ok": False, "error": f"Geçersiz JSON: {e}"})
            return

        try:
            if yol == "/api/scout":
                url = body.get("url", "")
                ad = body.get("ad", "")
                pasted_text = body.get("pasted_text", "")
                lens = "ventures" if body.get("lens") == "ventures" else "inovasyon"
                if not url:
                    self._send_json(400, {"ok": False, "error": "URL alanı boş olamaz"})
                    return
                res = otomatik_scout_analizi(url, ad, pasted_text=pasted_text, lens=lens)
                self._send_json(200, {"ok": True, "scout": res})
                return

            if yol == "/api/kesif/toplu":
                sonuc = kesif.toplu_baslat(
                    body.get("urls", ""), otomatik_scout_analizi, radar, guvenli_url_dogrula
                )
                try:
                    veritabani.json_kaynaklarindan_senkronla(radar, kesif)
                except Exception:
                    pass
                self._send_json(200, {"ok": True, **sonuc})
                return

            if yol == "/api/kesif/baglam_ara":
                sonuc = kesif.baglam_ara(
                    baglam=str(body.get("baglam", "")),
                    kategori=str(body.get("kategori", "")),
                    otomatik_havuza_ekle=bool(body.get("otomatik_havuza_ekle", False)),
                    ua=BROWSER_UA,
                    scout_fn=otomatik_scout_analizi,
                    radar_mod=radar,
                    guvenli_url_fn=guvenli_url_dogrula,
                    url_kontrol_fn=guvenli_dis_url_mi,
                    redirect_handler_cls=SafeRedirectHandler,
                    arama_modu=str(body.get("arama_modu", "tumu")),
                    kaydet_oturum=True,
                    ai_sentez_kullan=bool(body.get("ai_sentez_kullan", False)),
                )
                self._send_json(200, {"ok": True, **sonuc})
                return

            if yol == "/api/kesif/oturum/sil":
                self._send_json(200, {"ok": veritabani.oturum_sil(str(body.get("id", "")))})
                return

            if yol == "/api/studyo/taslak":
                t_res = veritabani.taslak_kaydet(body)
                self._send_json(200, {"ok": True, "taslak": t_res})
                return

            if yol == "/api/studyo/taslak/sil":
                self._send_json(200, {"ok": veritabani.taslak_sil(str(body.get("id", "aktif")))})
                return

            if yol == "/api/veritabani/ayarlar":
                guncel = veritabani.ayarlar_kaydet(body)
                self._send_json(200, {"ok": True, "ayarlar": guncel})
                return

            if yol == "/api/veritabani/senkronla":
                res = veritabani.bulut_senkronla(
                    radar_mod=radar,
                    kesif_mod=kesif,
                    hedef=str(body.get("hedef", "tumu")),
                )
                self._send_json(200, res)
                return

            if yol == "/api/kesif/periyodik_ayar":
                guncel = kesif.periyodik_ayar_kaydet(body)
                self._send_json(200, {"ok": True, "periyodik": guncel})
                return

            if yol == "/api/kesif/periyodik_calistir":
                sonuc = kesif.periyodik_tarama_calistir(
                    ua=BROWSER_UA,
                    scout_fn=otomatik_scout_analizi,
                    radar_mod=radar,
                    guvenli_url_fn=guvenli_url_dogrula,
                    url_kontrol_fn=guvenli_dis_url_mi,
                    redirect_handler_cls=SafeRedirectHandler,
                )
                self._send_json(200, sonuc)
                return

            if yol == "/api/kesif/sil":
                self._send_json(200, {"ok": kesif.havuz_sil(str(body.get("id", "")))})
                return

            if yol == "/api/kesif/haberler":
                self._send_json(
                    200,
                    {"ok": True, **kesif.haberleri_tara(BROWSER_UA, guvenli_dis_url_mi, SafeRedirectHandler)},
                )
                return

            if yol == "/api/kesif/kaynaklar":
                self._send_json(200, {"ok": True, "kaynaklar": kesif.kaynaklari_kaydet(body, guvenli_dis_url_mi)})
                return

            if yol == "/api/atlas/refresh":
                res = atlas_intel.refresh_atlas_live(
                    ua=BROWSER_UA,
                    url_kontrol_fn=guvenli_dis_url_mi,
                    redirect_handler_cls=SafeRedirectHandler,
                )
                self._send_json(200, res)
                return

            if yol == "/api/atlas/benchmark/save":
                grp = atlas_intel.save_benchmark_item(
                    group_name=str(body.get("group") or ""),
                    item_dict=body.get("item") or body,
                    unit=body.get("unit"),
                    scale_max=body.get("scale_max"),
                    threshold=body.get("threshold"),
                )
                self._send_json(200, {"ok": True, "group": grp})
                return

            if yol == "/api/atlas/regulation/save":
                reg = atlas_intel.save_regulation(body)
                self._send_json(200, {"ok": True, "regulation": reg})
                return

            if yol == "/api/kuyruk/ekle":
                g = kesif.kuyruk_ekle(body.get("ad", ""), body.get("url", ""), body.get("not", ""), body.get("odak", ""))
                self._send_json(200, {"ok": True, "gorev": g})
                return

            if yol == "/api/kuyruk/durum":
                ok = kesif.kuyruk_durum_guncelle(str(body.get("id", "")), str(body.get("durum", "")))
                self._send_json(200, {"ok": ok})
                return

            if yol == "/api/expert_opinion":
                ad = (body.get("ad") or "Startup").strip()
                alan = body.get("alan") if body.get("alan") in radar.ALANLAR else "endustriyel-ai"
                puanlar_raw = body.get("puanlar") or {c: 3 for c in radar.AGIRLIKLAR}
                puanlar = {c: max(1, min(5, int(puanlar_raw.get(c, 3)))) for c in radar.AGIRLIKLAR}
                skor_v = radar.skor_hesapla(puanlar)
                bayraklar_v = body.get("kirmizi_bayraklar") or []
                oneri_v = radar.oneri_hesapla(skor_v, bayraklar_v)
                fon_v = dict(body.get("fon") or {})
                y_raw = fon_v.get("yatirimcilar")
                if isinstance(y_raw, str):
                    fon_v["yatirimcilar"] = [x.strip() for x in y_raw.split(",") if x.strip()]
                cvc_sinif_v = fincept_intel.yatirimci_siniflandir(fon_v.get("yatirimcilar") or [], [])
                base_tv = fincept_intel.tupras_ventures_cvc_hesapla(
                    {
                        "ad": ad,
                        "alan": alan,
                        "ozet": body.get("ozet") or "",
                        "saha": body.get("saha") or {},
                        "puanlar": puanlar,
                        "fon": fon_v,
                        "fiyat_bilgisi": body.get("fiyat_bilgisi") or "",
                    },
                    cvc_sinif_v,
                )
                cvc_p = body.get("cvc_puanlar") or {}
                cvc_v = cvc_manuel_hesapla(base_tv, cvc_p, body.get("cvc_gerekceler"))
                slug_k = radar.slugify(ad)
                os_rec = osint_hepsini_yukle().get(slug_k) or {}
                os_sk = (os_rec.get("degerlendirme") or {}).get("skor")
                yorum = uzman_yorumu_uret(
                    ad=ad,
                    alan=alan,
                    skor=skor_v,
                    oneri=oneri_v,
                    cvc_skor=cvc_v["cvc_skor"],
                    cvc_karar=cvc_v["karar"],
                    saha=body.get("saha") or {},
                    mimari=body.get("mimari") or {},
                    fon=fon_v,
                    ic_eslesmeler=[],
                    osint_skor=os_sk,
                    puanlar=puanlar,
                    alan_kanitlari=body.get("alan_kanitlari") or {},
                )
                portfoy_eslesme_v = cvc_v.get("portfoy_eslesme") or fincept_intel.ventures_portfoy_eslestir(
                    alan, ad, f"{body.get('ozet') or ''} {(body.get('ventures_notlari') or {}).get('yatirim_tezi') or ''}"
                )
                v_yorum = ventures_uzman_yorumu_uret(
                    ad=ad,
                    alan=alan,
                    tv_cvc=cvc_v,
                    cvc_sinif=cvc_sinif_v,
                    portfoy_eslesme=portfoy_eslesme_v,
                    fon=fon_v,
                    ventures_notlari=body.get("ventures_notlari") or {},
                    kirmizi_bayraklar=bayraklar_v,
                    osint_skor=os_sk,
                )
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "uzman_yorumu": yorum,
                        "ventures_uzman_yorumu": v_yorum,
                        "portfoy_eslesme": portfoy_eslesme_v,
                        "tupras_ventures": cvc_v,
                        "cvc_sinif": cvc_sinif_v,
                    },
                )
                return

            if yol == "/api/radar/status":
                self._handle_radar_status(body)
                return

            if yol == "/api/radar/save":
                self._handle_radar_save(body)
                return

            if yol == "/api/aksiyon/save":
                self._handle_aksiyon_save(body)
                return

            if yol == "/api/poc/save":
                self._handle_poc_save(body)
                return

            if yol == "/api/portfoy/save":
                self._handle_portfoy_save(body)
                return

            if yol == "/api/not/add":
                self._handle_not_add(body)
                return

            self._send_json(404, {"ok": False, "error": f"Bilinmeyen uç nokta: {yol}"})
        except ValueError as ve:
            self._send_json(400, {"ok": False, "error": str(ve)})
        except Exception as e:
            traceback.print_exc()
            self._send_json(500, {"ok": False, "error": str(e)})

    def _handle_radar_status(self, body: dict):
        slug = radar.slugify(str(body.get("slug") or body.get("ad") or ""))
        yeni_durum = str(body.get("karar_durumu") or "").strip()
        if not slug:
            raise ValueError("Startup slug veya adı zorunludur.")
        if yeni_durum not in KARAR_DURUMLARI:
            raise ValueError(f"Geçersiz karar durumu: {yeni_durum}")
        with STORAGE_LOCK:
            db = radar.db_yukle()
            kayitlar = db.get("kayitlar", {})
            if slug not in kayitlar:
                raise ValueError(f"Radar kaydı bulunamadı: {slug}")
            rec = kayitlar[slug]
            onceki = rec.get("karar_durumu") or "Aday"
            rec["karar_durumu"] = yeni_durum
            gecmis = list(rec.get("gecmis") or [])
            tv_g = ((rec.get("fincept") or {}).get("tupras_ventures")) or {}
            gecmis.insert(
                0,
                {
                    "tarih": dt.datetime.now().isoformat(timespec="seconds"),
                    "skor": rec.get("skor", 0),
                    "cvc_skor": tv_g.get("cvc_skor", 60.0),
                    "oneri": rec.get("oneri", ""),
                    "karar_durumu": yeni_durum,
                    "ozet": f"Karar durumu: {onceki} → {yeni_durum}",
                },
            )
            rec["gecmis"] = gecmis[:15]
            radar.db_kaydet(db)
            _atomik_yaz_text(GELEN_DIR / f"{slug}.json", json.dumps(rec, ensure_ascii=False, indent=2))
        self._send_json(200, {"ok": True, "slug": slug, "karar_durumu": yeni_durum, "gecmis": rec["gecmis"]})

    def _handle_radar_save(self, k: dict):
        ad = (k.get("ad") or "").strip()
        if not ad:
            raise ValueError("Startup adı ('ad') zorunludur.")

        slug = radar.slugify(ad)
        with STORAGE_LOCK:
            db = radar.db_yukle()
            mevcut = db.get("kayitlar", {}).get(slug, {})

            puanlar = {}
            for crit in radar.AGIRLIKLAR:
                raw_v = (k.get("puanlar") or {}).get(crit, mevcut.get("puanlar", {}).get(crit, 3))
                puanlar[crit] = max(1, min(5, int(raw_v)))

            gerekceler = dict(mevcut.get("puan_gerekceleri") or {})
            for crit in radar.AGIRLIKLAR:
                g = (k.get("puan_gerekceleri") or {}).get(crit)
                if g is not None and str(g).strip():
                    gerekceler[crit] = str(g).strip()
                elif crit not in gerekceler or not gerekceler[crit]:
                    gerekceler[crit] = "Web Komuta Merkezi Stüdyosu üzerinden değerlendirildi."

            kaynaklar = list(k.get("kaynaklar") or mevcut.get("kaynaklar") or [])
            web_url = guvenli_url_dogrula(k.get("web") or mevcut.get("web") or "") or (k.get("web") or "")
            bugun_s = dt.date.today().isoformat()
            for src in kaynaklar:
                t = src.get("tier")
                if isinstance(t, str):
                    src["tier"] = 1 if ("1" in t or "birincil" in t.lower()) else 2
                elif not isinstance(t, int):
                    src["tier"] = 1
            mevcut_urller = {s.get("url") for s in kaynaklar if s.get("url")}
            if web_url and web_url not in mevcut_urller:
                kaynaklar.insert(0, {"url": web_url, "baslik": f"{ad} Resmi Web Sitesi", "tier": 1, "tarih": bugun_s})
                mevcut_urller.add(web_url)
            dom_s = osint_enrich.clean_domain(web_url) if web_url else ""
            if len(kaynaklar) < 3 and dom_s:
                rdap_u = f"https://rdap.org/domain/{dom_s}"
                if rdap_u not in mevcut_urller:
                    kaynaklar.append({"url": rdap_u, "baslik": f"{dom_s} RDAP Domain Sicili", "tier": 1, "tarih": bugun_s})
                crt_u = f"https://crt.sh/?q={dom_s}"
                if len(kaynaklar) < 3 and crt_u not in mevcut_urller:
                    kaynaklar.append({"url": crt_u, "baslik": f"{dom_s} SSL/TLS Şeffaflığı (crt.sh)", "tier": 2, "tarih": bugun_s})

            saha_in = k.get("saha") or {}
            saha_old = mevcut.get("saha") or {}
            ham_atex = saha_in.get("atex_iecex") or saha_old.get("atex_iecex") or "Teyit edilmedi"
            if ham_atex == "Belirsiz":
                ham_atex = "Teyit edilmedi"
            elif ham_atex == "Kısmi":
                ham_atex = "Süreçte"
            saha = {
                "atex_iecex": ham_atex,
                "sertifika_detay": saha_in.get("sertifika_detay") or saha_old.get("sertifika_detay") or "Doğrulama bekleniyor",
                "ip_sicaklik": saha_in.get("ip_sicaklik") or saha_old.get("ip_sicaklik") or "Belirtilmedi",
                "haberlesme": saha_in.get("haberlesme") or saha_old.get("haberlesme") or "Belirtilmedi",
            }

            mim_in = k.get("mimari") or {}
            mim_old = mevcut.get("mimari") or {}
            mimari = {
                "deployment": mim_in.get("deployment")
                or mim_old.get("deployment")
                or "On-prem / hibrit teyit bekliyor",
                "veri_lokasyonu": mim_in.get("veri_lokasyonu")
                or mim_old.get("veri_lokasyonu")
                or "Müşteri rafineri içi tercih edilir",
                "entegrasyonlar": mim_in.get("entegrasyonlar")
                or mim_old.get("entegrasyonlar")
                or "REST / OPC UA",
            }

            bayraklar = k.get("kirmizi_bayraklar")
            if bayraklar is None:
                bayraklar = list(mevcut.get("kirmizi_bayraklar") or [])
            else:
                bayraklar = list(bayraklar)

            use_cases = k.get("tupras_use_case")
            if isinstance(use_cases, str):
                use_cases = [s.strip() for s in use_cases.splitlines() if s.strip()]
            if not use_cases:
                use_cases = mevcut.get("tupras_use_case") or ["Tüpraş saha kullanım senaryosu detaylandırılacak"]

            acik_sorular = k.get("acik_sorular")
            if isinstance(acik_sorular, str):
                acik_sorular = [s.strip() for s in acik_sorular.splitlines() if s.strip()]
            if acik_sorular is None:
                acik_sorular = list(mevcut.get("acik_sorular") or [])
            else:
                acik_sorular = list(acik_sorular)

            skor_on = radar.skor_hesapla(puanlar)
            if skor_on >= 60:
                varsayilan_bayraklar = [
                    {"bayrak": "Türkiye içi yerel entegratör ve saha bakım SLA kapasitesi PoC öncesi doğrulanmalıdır", "kritik": False},
                    {"bayrak": "10–30K EUR PoC bütçe tavanı ve on-prem/air-gapped veri mimarisi sözleşmede teyit edilmelidir", "kritik": False},
                ]
                for vb in varsayilan_bayraklar:
                    if len(bayraklar) >= 2:
                        break
                    bayraklar.append(vb)
                varsayilan_sorular = [
                    "Tüpraş rafinerilerinde %100 dış bulutsuz (on-prem / air-gapped) PoC kurulumunu destekliyor musunuz?",
                    "4-6 haftalık dar kapsamlı PoC toplam bedeli 10.000 – 30.000 EUR aralığında sunulabiliyor mu?",
                ]
                for vs in varsayilan_sorular:
                    if len(acik_sorular) >= 2:
                        break
                    if vs not in acik_sorular:
                        acik_sorular.append(vs)

            fon_in = k.get("fon") or mevcut.get("fon") or {}
            if isinstance(fon_in.get("yatirimcilar"), str):
                y_list = [x.strip() for x in fon_in["yatirimcilar"].split(",") if x.strip()]
            else:
                y_list = fon_in.get("yatirimcilar") or []

            karar_durumu = k.get("karar_durumu") or mevcut.get("karar_durumu") or ("Kısa Liste" if skor_on >= 75 else "İnceleniyor")
            if karar_durumu not in KARAR_DURUMLARI:
                karar_durumu = "İnceleniyor"

            ventures_not_in = k.get("ventures_notlari") if isinstance(k.get("ventures_notlari"), dict) else (mevcut.get("ventures_notlari") or {})
            ventures_notlari = {
                "degerleme_bilet": str(ventures_not_in.get("degerleme_bilet") or "").strip(),
                "gelir_arr": str(ventures_not_in.get("gelir_arr") or "").strip(),
                "yatirim_rolu": str(ventures_not_in.get("yatirim_rolu") or "").strip(),
                "huni_asama": str(ventures_not_in.get("huni_asama") or "").strip(),
                "yatirim_tezi": str(ventures_not_in.get("yatirim_tezi") or "").strip(),
            }
            kaynak_ekip = k.get("kaynak_ekip") if k.get("kaynak_ekip") in ("inovasyon", "ventures") else (mevcut.get("kaynak_ekip") or "inovasyon")

            kayit = {
                "ad": ad,
                "web": web_url,
                "ulke": (k.get("ulke") or mevcut.get("ulke") or "Bilinmiyor").strip(),
                "kurulus_yili": k.get("kurulus_yili") or mevcut.get("kurulus_yili") or "",
                "calisan": k.get("calisan") or mevcut.get("calisan") or "",
                "tip": k.get("tip") or mevcut.get("tip") or "Startup / Scale-up",
                "alan": k.get("alan") if k.get("alan") in radar.ALANLAR else (mevcut.get("alan") or "endustriyel-ai"),
                "alt_alan": k.get("alt_alan") or mevcut.get("alt_alan") or "",
                "karar_durumu": karar_durumu,
                "ozet": (k.get("ozet") or mevcut.get("ozet") or f"{ad} endüstriyel çözüm aday kaydı.").strip(),
                "tupras_use_case": use_cases,
                "referanslar": k.get("referanslar") if k.get("referanslar") is not None else (mevcut.get("referanslar") or []),
                "saha": saha,
                "mimari": mimari,
                "fon": {
                    "toplam": fon_in.get("toplam", ""),
                    "son_tur": fon_in.get("son_tur", ""),
                    "yatirimcilar": y_list,
                },
                "trl": k.get("trl") or mevcut.get("trl") or "TRL 7-8",
                "tr_partner": k.get("tr_partner") or mevcut.get("tr_partner") or "Doğrulama bekliyor",
                "fiyat_bilgisi": k.get("fiyat_bilgisi") or mevcut.get("fiyat_bilgisi") or "PoC teklifi istenecek",
                "puanlar": puanlar,
                "puan_gerekceleri": gerekceler,
                "kirmizi_bayraklar": bayraklar,
                "acik_sorular": acik_sorular,
                "kaynaklar": kaynaklar,
                "alan_kanitlari": k.get("alan_kanitlari") or mevcut.get("alan_kanitlari") or {},
                "guven": k.get("guven") or mevcut.get("guven") or "Orta",
                "tarama_tarihi": k.get("tarama_tarihi") or dt.date.today().isoformat(),
                "notlar": k.get("notlar") if k.get("notlar") is not None else mevcut.get("notlar", ""),
                "kaynak_ekip": kaynak_ekip,
                "ventures_notlari": ventures_notlari,
            }

            hatalar, uyarilar = radar.dogrula(kayit)
            if hatalar:
                raise ValueError("Şema doğrulama hatası: " + " | ".join(hatalar))

            kayit["skor"] = radar.skor_hesapla(kayit["puanlar"])
            kayit["oneri"] = radar.oneri_hesapla(kayit["skor"], kayit["kirmizi_bayraklar"])
            eslesmeler = radar.eslesme_bul(kayit["ad"])
            kayit["portfoyde"] = any(e[0] == "portföy" for e in eslesmeler)

            # Fincept Dual-Lens hesapla (Open Innovation TCO + Tüpraş Ventures CVC)
            cvc_sinif = fincept_intel.yatirimci_siniflandir(
                kayit["fon"].get("yatirimcilar", []), kayit.get("referanslar", [])
            )
            poc_tco = fincept_intel.poc_tco_hesapla(kayit)
            tv_cvc = fincept_intel.tupras_ventures_cvc_hesapla(kayit, cvc_sinif)
            if k.get("cvc_puanlar") or k.get("cvc_gerekceler"):
                tv_cvc = cvc_manuel_hesapla(tv_cvc, k.get("cvc_puanlar"), k.get("cvc_gerekceler"))
            kayit["fincept"] = {
                "guncelleme_tarihi": dt.date.today().isoformat(),
                "yatirimci_sinif": cvc_sinif,
                "poc_tco": poc_tco,
                "tupras_ventures": tv_cvc,
            }

            os_rec = osint_hepsini_yukle().get(slug) or {}
            os_sk = (os_rec.get("degerlendirme") or {}).get("skor")
            otomatik_yorum = uzman_yorumu_uret(
                ad=kayit["ad"],
                alan=kayit["alan"],
                skor=kayit["skor"],
                oneri=kayit["oneri"],
                cvc_skor=tv_cvc["cvc_skor"],
                cvc_karar=tv_cvc["karar"],
                saha=kayit["saha"],
                mimari=kayit["mimari"],
                fon=kayit["fon"],
                ic_eslesmeler=[],
                osint_skor=os_sk,
                puanlar=kayit["puanlar"],
                alan_kanitlari=kayit["alan_kanitlari"],
            )
            if isinstance(k.get("uzman_yorumu"), dict) and k["uzman_yorumu"].get("ozet_gorus"):
                merged_y = dict(otomatik_yorum)
                merged_y.update({x: v for x, v in k["uzman_yorumu"].items() if v})
                kayit["uzman_yorumu"] = merged_y
            else:
                kayit["uzman_yorumu"] = otomatik_yorum

            otomatik_v_yorum = ventures_uzman_yorumu_uret(
                ad=kayit["ad"],
                alan=kayit["alan"],
                tv_cvc=tv_cvc,
                cvc_sinif=cvc_sinif,
                portfoy_eslesme=tv_cvc.get("portfoy_eslesme") or [],
                fon=kayit["fon"],
                ventures_notlari=ventures_notlari,
                kirmizi_bayraklar=kayit["kirmizi_bayraklar"],
                osint_skor=os_sk,
            )
            if isinstance(k.get("ventures_uzman_yorumu"), dict) and k["ventures_uzman_yorumu"].get("ozet_gorus"):
                merged_vy = dict(otomatik_v_yorum)
                merged_vy.update({x: v for x, v in k["ventures_uzman_yorumu"].items() if v})
                kayit["ventures_uzman_yorumu"] = merged_vy
            else:
                kayit["ventures_uzman_yorumu"] = otomatik_v_yorum

            gecmis = list(mevcut.get("gecmis") or [])
            gecmis.insert(
                0,
                {
                    "tarih": dt.datetime.now().isoformat(timespec="seconds"),
                    "skor": kayit["skor"],
                    "cvc_skor": tv_cvc["cvc_skor"],
                    "oneri": kayit["oneri"],
                    "karar_durumu": kayit["karar_durumu"],
                    "ozet": f"PoC {kayit['skor']}/100 ({kayit['oneri']}) | CVC {tv_cvc['cvc_skor']}/100 | Durum: {kayit['karar_durumu']}",
                },
            )
            kayit["gecmis"] = gecmis[:15]

            db.setdefault("kayitlar", {})[slug] = kayit
            radar.db_kaydet(db)

            GELEN_DIR.mkdir(parents=True, exist_ok=True)
            _atomik_yaz_text(GELEN_DIR / f"{slug}.json", json.dumps(kayit, ensure_ascii=False, indent=2))

        if web_url:
            try:
                osint_enrich.calistir_tek(web_url, kayit["ad"], kayit, kaydet=True)
            except Exception as e:
                uyarilar.append(f"OSINT kaydedilirken uyarı: {e}")

        try:
            radar.cmd_onepager(argparse.Namespace(ad=kayit["ad"]))
            radar.cmd_export(argparse.Namespace())
        except Exception as e:
            uyarilar.append(f"Rapor çıktısı üretilirken uyarı: {e}")

        # Değişiklik günlüğüne kaydet
        with STORAGE_LOCK:
            takip = takip_yukle()
            takip.setdefault("degisiklik_gunlugu", []).insert(
                0,
                {
                    "id": f"log-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "sirket": ad,
                    "degisiklik": "Radar Güncellendi" if mevcut else "Radara Eklendi",
                    "onceki_ozet": f"Önceki PoC: {mevcut.get('skor', '-')}" if mevcut else "Yeni tarama",
                    "guncel_ozet": f"PoC Skor: {kayit['skor']}/100 ({kayit['oneri']}) | CVC: {tv_cvc['cvc_skor']}/100 | Durum: {kayit['karar_durumu']}",
                    "tarih": dt.date.today().isoformat(),
                    "kanit_url": web_url,
                },
            )
            takip_kaydet(takip)

        try:
            veritabani.json_kaynaklarindan_senkronla(radar, kesif)
            if veritabani.ayarlar_oku().get("otomatik_drive_senkron"):
                threading.Thread(
                    target=veritabani.bulut_senkronla,
                    kwargs={"radar_mod": radar, "kesif_mod": kesif, "hedef": "tumu"},
                    daemon=True,
                ).start()
        except Exception:
            pass

        self._send_json(
            200,
            {
                "ok": True,
                "slug": slug,
                "kayit": kayit,
                "uyarilar": uyarilar,
            },
        )

    def _handle_aksiyon_save(self, body: dict):
        with STORAGE_LOCK:
            takip = takip_yukle()
            aksiyonlar = takip.setdefault("aksiyonlar", [])
            aks_id = (body.get("id") or "").strip()

            hedef = None
            for a in aksiyonlar:
                if aks_id and a.get("id") == aks_id:
                    hedef = a
                    break

            bugun = dt.date.today().isoformat()
            if hedef is None:
                yeni_no = len(aksiyonlar) + 1
                hedef = {
                    "id": aks_id or f"aks-{yeni_no:03d}-{dt.datetime.now().strftime('%H%M%S')}",
                    "sirket": (body.get("sirket") or "Genel").strip(),
                    "aksiyon": (body.get("aksiyon") or "").strip(),
                    "neden_simdi": (body.get("neden_simdi") or "").strip(),
                    "oneri_hedef": (body.get("oneri_hedef") or bugun).strip(),
                    "kalan_gun": body.get("kalan_gun", 0),
                    "oncelik": (body.get("oncelik") or "Orta").strip(),
                    "durum": (body.get("durum") or "Açık").strip(),
                    "kaynak_tarihi": (body.get("kaynak_tarihi") or bugun).strip(),
                    "kanit_url": (body.get("kanit_url") or "").strip(),
                    "kisisel_not": (body.get("kisisel_not") or "").strip(),
                    "tamamlandi": bool(body.get("tamamlandi", False)),
                }
                if not hedef["aksiyon"]:
                    raise ValueError("Aksiyon açıklaması boş olamaz.")
                aksiyonlar.insert(0, hedef)
                olay = "Aksiyon Eklendi"
            else:
                for alan in (
                    "sirket",
                    "aksiyon",
                    "neden_simdi",
                    "oneri_hedef",
                    "oncelik",
                    "durum",
                    "kanit_url",
                    "kisisel_not",
                ):
                    if alan in body and body[alan] is not None:
                        hedef[alan] = str(body[alan]).strip()
                if "kalan_gun" in body:
                    hedef["kalan_gun"] = body["kalan_gun"]
                if "tamamlandi" in body:
                    hedef["tamamlandi"] = bool(body["tamamlandi"])
                    if hedef["tamamlandi"] and "tamamlandı" not in (hedef.get("durum") or "").lower():
                        hedef["durum"] = "Tamamlandı"
                olay = "Aksiyon Tamamlandı" if hedef.get("tamamlandi") else "Aksiyon Güncellendi"

            takip.setdefault("degisiklik_gunlugu", []).insert(
                0,
                {
                    "id": f"log-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "sirket": hedef["sirket"],
                    "degisiklik": olay,
                    "onceki_ozet": "",
                    "guncel_ozet": f"[{hedef['oncelik']}] {hedef['aksiyon'][:160]}",
                    "tarih": bugun,
                    "kanit_url": hedef.get("kanit_url", ""),
                },
            )
            takip_kaydet(takip)
        self._send_json(200, {"ok": True, "aksiyon": hedef})

    def _handle_poc_save(self, body: dict):
        with STORAGE_LOCK:
            takip = takip_yukle()
            sozlesmeler = takip.setdefault("poc_sozlesmeler", [])
            poc_id = (body.get("id") or "").strip()
            sirket = (body.get("sirket") or "").strip()

            hedef = None
            for row in sozlesmeler:
                if (poc_id and row.get("id") == poc_id) or (
                    sirket and row.get("sirket", "").lower() == sirket.lower()
                ):
                    hedef = row
                    break

            if hedef is None:
                if not sirket:
                    raise ValueError("Şirket adı zorunludur.")
                hedef = {
                    "id": poc_id or f"poc-{len(sozlesmeler)+1:03d}",
                    "sirket": sirket,
                    "nda_durumu": body.get("nda_durumu", "Açık / Başlatılmadı"),
                    "nda_tarihi": body.get("nda_tarihi", ""),
                    "poc_durumu": body.get("poc_durumu", "Başlatılmadı"),
                    "poc_tarihi": body.get("poc_tarihi", ""),
                    "dosya_yolu": body.get("dosya_yolu", ""),
                    "acik_eksik": body.get("acik_eksik", ""),
                    "son_dogrulama": dt.date.today().isoformat(),
                    "kanit_url": body.get("kanit_url", ""),
                    "not": body.get("not", ""),
                }
                sozlesmeler.append(hedef)
            else:
                for alan in (
                    "sirket",
                    "nda_durumu",
                    "nda_tarihi",
                    "poc_durumu",
                    "poc_tarihi",
                    "dosya_yolu",
                    "acik_eksik",
                    "son_dogrulama",
                    "kanit_url",
                    "not",
                ):
                    if alan in body and body[alan] is not None:
                        hedef[alan] = str(body[alan]).strip()

            takip_kaydet(takip)
        self._send_json(200, {"ok": True, "poc": hedef})

    def _handle_portfoy_save(self, body: dict):
        ad = (body.get("ad") or "").strip()
        if not ad:
            raise ValueError("Şirket adı zorunludur.")
        yeni_asama = (body.get("asama") or "Yeni sinyal / İlk temas").strip()
        yeni_alan = (body.get("alan") or "ai-analitik").strip()
        yeni_ozet = (body.get("ozet") or "").strip()
        diger_adlar = (body.get("diger_adlar") or "").strip()

        with STORAGE_LOCK:
            satirlar = radar.portfoy_yukle()
            bulunan = None
            for r in satirlar:
                if r.get("ad", "").strip().lower() == ad.lower():
                    bulunan = r
                    break

            onceki_asama = ""
            if bulunan is not None:
                onceki_asama = bulunan.get("asama", "")
                bulunan["asama"] = yeni_asama
                if "alan" in body and yeni_alan in radar.ALANLAR:
                    bulunan["alan"] = yeni_alan
                if "ozet" in body:
                    bulunan["ozet"] = yeni_ozet
                if "diger_adlar" in body:
                    bulunan["diger_adlar"] = diger_adlar
                kayit_row = bulunan
            else:
                kayit_row = {
                    "ad": ad,
                    "diger_adlar": diger_adlar,
                    "alan": yeni_alan if yeni_alan in radar.ALANLAR else "ai-analitik",
                    "asama": yeni_asama,
                    "ozet": yeni_ozet or "Komuta Merkezi üzerinden portföye eklendi.",
                }
                satirlar.append(kayit_row)

            portfoy_csv_yaz(satirlar)

            takip = takip_yukle()
            takip.setdefault("degisiklik_gunlugu", []).insert(
                0,
                {
                    "id": f"log-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "sirket": ad,
                    "degisiklik": "Portföy Aşaması Güncellendi" if bulunan else "Portföye Eklendi",
                    "onceki_ozet": onceki_asama or "-",
                    "guncel_ozet": f"Aşama: {kayit_row['asama']} | Alan: {kayit_row['alan']}",
                    "tarih": dt.date.today().isoformat(),
                    "kanit_url": "portfoy.csv",
                },
            )
            takip_kaydet(takip)
        self._send_json(200, {"ok": True, "portfoy_row": kayit_row})

    def _handle_not_add(self, body: dict):
        metin = (body.get("metin") or "").strip()
        if not metin:
            raise ValueError("Not metni boş olamaz.")
        sirket = (body.get("sirket") or "Genel").strip()
        etiket = (body.get("etiket") or "Toplantı Notu").strip()
        with STORAGE_LOCK:
            takip = takip_yukle()
            yeni_not = {
                "id": f"not-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}",
                "tarih": dt.date.today().isoformat(),
                "sirket": sirket,
                "etiket": etiket,
                "metin": metin,
            }
            takip.setdefault("hizli_notlar", []).insert(0, yeni_not)
            takip_kaydet(takip)
        self._send_json(200, {"ok": True, "not": yeni_not})


def sunucu_baslat(port: int = 8080, open_browser: bool = True):
    host = "127.0.0.1"
    try:
        veritabani.sema_hazirla()
        veritabani.json_kaynaklarindan_senkronla(radar, kesif)
    except Exception as e:
        print(f"SQLite başlangıç senkron uyarısı: {e}")
    kesif.periyodik_zamanlayici_baslat(
        ua=BROWSER_UA,
        scout_fn=otomatik_scout_analizi,
        radar_mod=radar,
        guvenli_url_fn=guvenli_url_dogrula,
        url_kontrol_fn=guvenli_dis_url_mi,
        redirect_handler_cls=SafeRedirectHandler,
    )
    server = ThreadingHTTPServer((host, port), RadarHandler)
    url = f"http://{host}:{port}"
    print(f"Tüpraş Startup Radar – Kişisel Komuta Merkezi çalışıyor: {url}")
    print(f"Proje kökü: {KOK}")
    if open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu durduruluyor...")
    finally:
        server.server_close()


def main():
    p = argparse.ArgumentParser(description="Tüpraş Startup Radar Yerel Web Uygulaması")
    p.add_argument("--port", type=int, default=8080, help="HTTP portu (varsayılan: 8080)")
    p.add_argument("--no-open", action="store_true", help="Tarayıcıyı otomatik açma")
    args = p.parse_args()
    sunucu_baslat(port=args.port, open_browser=not args.no_open)


if __name__ == "__main__":
    main()
