#!/usr/bin/env python3
"""
atlas_intel.py - Atlas Endüstriyel Dekarbonizasyon & Pazar İstihbaratı Modülü.

Atlas Radar (`atls/atlas_radar_team.html` & `atlas_radar_public.html`) tüm özelliklerini,
veri katmanlarını, canlı kaynaklarını, maliyet/karbon kıyaslamalarını, mevzuat takibini ve
Dış Paylaşım (`public`) / Ekip İçi (`team`) profil tabanlı bağımsız HTML dışa aktarımını
Tüpraş Startup Radar'a entegre eder.

Yalnızca Python 3.10+ standart kütüphanesi kullanır (CONSTRAINTS.md uyumlu).
Dış HTTP sorgularında Tüpraş/Koç iç verileri asla yer almaz.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import threading
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DATA = KOK / "data"
ATLAS_DATA_JSON = DATA / "atlas_data.json"
ATLS_DIR = KOK.parent / "atls"

LOCK = threading.RLock()
DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

THEMES = [
    {"id": "hydrogen", "name": "Hidrojen Ekonomisi", "label": "Hidrojen"},
    {"id": "ccus", "name": "Karbon Yakalama ve Kullanımı", "label": "CCUS"},
    {"id": "low_carbon_fuels", "name": "Düşük Karbonlu Yakıtlar (SAF / e-yakıt)", "label": "SAF / e-yakıt"},
    {"id": "industrial_efficiency", "name": "Endüstriyel Verimlilik ve Ayrıştırma", "label": "Verimlilik & Ayrıştırma"},
    {"id": "storage_heat", "name": "Enerji Depolama ve Endüstriyel Isı", "label": "Depolama & Isı"},
]

SIGNAL_TYPES = {
    "funding": "Fonlama",
    "facility_opening": "Tesis",
    "customer_announcement": "Müşteri / anlaşma",
    "publication": "Yayın",
    "regulatory_signal": "Mevzuat",
    "partnership": "Ortaklık",
    "weak_signal": "Erken sinyal",
    "pilot": "Pilot",
    "government_grant": "Hibe",
    "commercial_deployment": "Ticari kurulum",
    "patent": "Patent",
}

ATLAS_RSS_FEEDS = [
    {"ad": "Fuel Cells Works", "url": "https://fuelcellsworks.com/feed/", "specialist": True, "default_theme": "hydrogen"},
    {"ad": "Hydrogen Central", "url": "https://hydrogen-central.com/feed/", "specialist": True, "default_theme": "hydrogen"},
    {"ad": "Hydrogen Europe", "url": "https://hydrogeneurope.eu/feed/", "specialist": True, "default_theme": "hydrogen"},
    {"ad": "gasworld", "url": "https://www.gasworld.com/feed/", "specialist": True, "default_theme": "hydrogen"},
    {"ad": "SAF Investor", "url": "https://www.safinvestor.com/feed/", "specialist": True, "default_theme": "low_carbon_fuels"},
    {"ad": "Bioenergy International", "url": "https://bioenergyinternational.com/feed/", "specialist": True, "default_theme": "low_carbon_fuels"},
    {"ad": "Energy Storage News", "url": "https://www.energy-storage.news/feed/", "specialist": True, "default_theme": "storage_heat"},
    {"ad": "Carbon Brief", "url": "https://www.carbonbrief.org/feed/", "specialist": True, "default_theme": "ccus"},
    {"ad": "Canary Media", "url": "https://www.canarymedia.com/rss.rss", "specialist": False, "default_theme": None},
    {"ad": "CleanTechnica", "url": "https://cleantechnica.com/feed/", "specialist": False, "default_theme": None},
    {"ad": "Power Magazine", "url": "https://www.powermag.com/feed/", "specialist": False, "default_theme": None},
    {"ad": "TechCrunch Climate", "url": "https://techcrunch.com/category/climate/feed/", "specialist": False, "default_theme": None},
    {"ad": "pv magazine", "url": "https://www.pv-magazine.com/feed/", "specialist": False, "default_theme": None},
    {"ad": "Utility Dive", "url": "https://www.utilitydive.com/feeds/news/", "specialist": False, "default_theme": None},
    {"ad": "ESG Today", "url": "https://www.esgtoday.com/feed/", "specialist": False, "default_theme": None},
    {"ad": "Chemical Engineering Online", "url": "https://www.chemengonline.com/feed/", "specialist": False, "default_theme": None},
    {"ad": "Offshore Energy", "url": "https://www.offshore-energy.biz/feed/", "specialist": False, "default_theme": None},
    {"ad": "Sifted Climate Tech", "url": "https://sifted.eu/feed", "specialist": False, "default_theme": None},
    {"ad": "Latitude Media", "url": "https://www.latitudemedia.com/feed/", "specialist": False, "default_theme": None},
]

ATLAS_GNEWS_QUERIES = [
    {"label": "Google News H2 Funding", "query": '("green hydrogen" OR electrolyzer OR electrolyser) (funding OR raises OR Series OR grant) when:30d', "default_theme": "hydrogen"},
    {"label": "Google News H2 Projects", "query": '("green hydrogen" OR "clean hydrogen" OR ammonia) (plant OR facility OR pilot OR offtake) when:30d', "default_theme": "hydrogen"},
    {"label": "Google News CCUS Funding", "query": '("carbon capture" OR CCUS OR "direct air capture") (funding OR raises OR startup OR grant) when:30d', "default_theme": "ccus"},
    {"label": "Google News CCUS Projects", "query": '("carbon capture" OR CCUS OR "CO2 storage") (plant OR project OR deal OR offtake) when:30d', "default_theme": "ccus"},
    {"label": "Google News SAF & e-Fuel", "query": '("sustainable aviation fuel" OR SAF OR e-fuel OR "e-methanol") (plant OR funding OR offtake OR refinery) when:30d', "default_theme": "low_carbon_fuels"},
    {"label": "Google News Thermal Storage", "query": '("thermal energy storage" OR "heat battery" OR "industrial heat pump" OR LDES) (funding OR pilot OR deal OR startup) when:30d', "default_theme": "storage_heat"},
    {"label": "Google News Industrial Decarb", "query": '("industrial decarbonization" OR "membrane separation" OR "green steel" OR "low-carbon cement") (startup OR funding OR plant) when:30d', "default_theme": "industrial_efficiency"},
    {"label": "Google News Regulations", "query": '(CBAM OR RFNBO OR "ReFuelEU" OR CORSIA OR "45V" OR "emissions trading") (hydrogen OR carbon OR aviation OR refinery) when:30d', "default_theme": None},
    {"label": "Hydrogen Insight", "query": "site:hydrogeninsight.com when:30d", "default_theme": "hydrogen"},
    {"label": "Carbon Herald", "query": "site:carbonherald.com when:30d", "default_theme": "ccus"},
    {"label": "gasworld Industry", "query": "site:gasworld.com hydrogen OR carbon OR industrial when:30d", "default_theme": "hydrogen"},
    {"label": "Renewables Now", "query": "site:renewablesnow.com hydrogen OR storage OR biofuel when:30d", "default_theme": None},
    {"label": "EU-Startups / Funding", "query": "site:eu-startups.com OR site:techfundingnews.com climate OR hydrogen OR carbon OR energy when:30d", "default_theme": None},
    {"label": "ESG Dive / Crunchbase", "query": "site:esgdive.com OR site:crunchbase.com decarbonization OR hydrogen OR CCUS OR SAF when:30d", "default_theme": None},
]

ATLAS_OPENALEX_QUERIES = [
    {"query": "green hydrogen electrolyzer", "default_theme": "hydrogen"},
    {"query": "carbon capture utilization storage industrial", "default_theme": "ccus"},
    {"query": "sustainable aviation fuel e-fuel refinery", "default_theme": "low_carbon_fuels"},
    {"query": "industrial waste heat membrane separation decarbonization", "default_theme": "industrial_efficiency"},
    {"query": "thermal energy storage industrial heat battery", "default_theme": "storage_heat"},
]

_THEME_KEYWORDS = {
    "hydrogen": [
        r"\bhydrogen\b", r"\bh2\b", r"\belectroly[sz]er\b", r"\belectrolysis\b",
        r"\bpem\b", r"\baem\b", r"\bsoec\b", r"\bfuel cell\b", r"\bammonia\b", r"\brfnbo\b",
        r"\bgreen ammonia\b", r"\bhydrogen hub\b", r"\bsteam methane\b",
        r"\bblue hydrogen\b", r"\bturquoise hydrogen\b", r"\balkaline\b", r"\bsolid oxide\b",
    ],
    "ccus": [
        r"\bccus\b", r"\bccs\b", r"\bcarbon capture\b", r"\bdirect air capture\b", r"\bdac\b",
        r"\bco2\b", r"co₂", r"\bcarbon removal\b", r"\bcdr\b", r"\bcarbon sequestration\b",
        r"\bminerali[sz]ation\b", r"\bcarbon credit\b", r"\bpoint source\b", r"\bflue gas\b",
        r"\bamine\b", r"\bpost-combustion\b", r"\bgeological storage\b", r"\bcarbon storage\b",
    ],
    "low_carbon_fuels": [
        r"\bsaf\b", r"\bsustainable aviation fuel\b", r"\be-?fuel\b", r"\befuel\b", r"\be-?methanol\b",
        r"\bbiofuel\b", r"\bhefa\b", r"\bhydrotreated\b", r"\bbiodiesel\b", r"\bfischer-tropsch\b",
        r"\brng\b", r"\bbiomethane\b", r"\bsynthetic fuel\b", r"\brefueleu\b",
        r"\bbiogas\b", r"\bbiomass\b", r"\bbioethanol\b", r"\bmethanol\b", r"\bpyrolysis\b",
        r"\bgasification\b", r"\bsyngas\b", r"\brenewable diesel\b", r"\bhvo\b",
        r"\bwood pellet\b", r"\bbioenergy\b", r"\bjet fuel\b", r"\bpower-to-x\b", r"\bptl\b",
    ],
    "storage_heat": [
        r"\bthermal storage\b", r"\bthermal energy storage\b", r"\bindustrial heat\b",
        r"\bheat pump\b", r"\bheat battery\b", r"\bthermal battery\b", r"\benergy storage\b",
        r"\blong duration\b", r"\bldes\b", r"\bmolten salt\b", r"\bbattery storage\b",
        r"\bgrid battery\b", r"\bcompressed co2\b", r"\bbess\b", r"\bgrid-scale\b",
        r"\bmwh\b", r"\bgwh\b", r"\bflow battery\b", r"\biron-air\b", r"\bcompressed air\b",
        r"\bcaes\b", r"\bsteam turbine\b", r"\bdistrict heating\b", r"\belectrified heat\b",
        r"\bsodium-ion\b", r"\bvanadium\b",
    ],
    "industrial_efficiency": [
        r"\bmembrane\b", r"\bseparation\b", r"\bdesalination\b", r"\bwaste heat\b",
        r"\bindustrial efficiency\b", r"\blow-carbon cement\b", r"\bgreen steel\b",
        r"\bgeothermal\b", r"\bprocess optimization\b", r"\bdecarboni[sz]ation\b", r"\bcbam\b",
        r"\brefinery\b", r"\bpetrochemical\b", r"\bcement\b", r"\bsteel\b", r"\balumin(?:um|ium)\b",
        r"\bfertilizer\b", r"\bchemicals\b", r"\belectrification\b", r"\bheat recovery\b",
        r"\bindustrial decarbon\b", r"\bprocess heat\b", r"\bnet zero\b",
        r"\bscope 1\b", r"\bscope 3\b", r"\bemissions trading\b", r"\bets\b",
    ],
}

_NOISE_EXCLUDE_RE = re.compile(
    r"\b(electric car|sedan|suv|pickup truck|tesla model|car of the year|byd dolphin|xpeng|"
    r"hyundai ioniq|smartphone|iphone|homeowners|rooftop solar rebate|ebike|e-bike|scooter|ev sales)\b",
    flags=re.IGNORECASE,
)

_SIGNAL_RULES = [
    ("patent", [r"\bpatent\b", r"\bintellectual property\b"]),
    ("government_grant", [r"\bgrant\b", r"\bdoe\b.*\bfunding\b", r"\bdoe loans?\b", r"\binnovation fund\b", r"\bsubsid"]),
    ("funding", [
        r"\braises?\b", r"\braised\b", r"\bfunding\b", r"\bseries\s*[a-e]\b", r"\bseed round\b",
        r"\bpre-seed\b", r"\binvestment\b", r"\bmillion\b", r"\bbillion\b", r"\bsecures?\s*[\$€£]", r"\bventure\b",
    ]),
    ("regulatory_signal", [
        r"\bregulation\b", r"\bpolicy\b", r"\bmandate\b", r"\bcbam\b", r"\bdirective\b",
        r"\blegislation\b", r"\btariff\b", r"\bstandard\b", r"\bcompliance\b", r"\brfnbo\b",
    ]),
    ("pilot", [r"\bpilot\b", r"\btrial\b", r"\bdemonstration\b", r"\bfirst-of-a-kind\b", r"\bfoak\b"]),
    ("facility_opening", [
        r"\bopens?\b", r"\bfacility\b", r"\bplant\b", r"\bfactory\b", r"\bgigafactory\b",
        r"\bconstruction\b", r"\bcommission", r"\bgroundbreaking\b",
    ]),
    ("commercial_deployment", [r"\bcommercial\b", r"\bdeploy(?:ed|ment|s)?\b", r"\brolls? out\b", r"\boperational\b"]),
    ("partnership", [r"\bpartner(?:ship|s|ed)?\b", r"\bjoint venture\b", r"\bcollaborat", r"\bmemorandum\b", r"\bmou\b"]),
    ("customer_announcement", [r"\bdeal\b", r"\bofftake\b", r"\bcontract\b", r"\bagreement\b", r"\bcustomer\b", r"\bsigns?\b"]),
]


def _atomik_yaz(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def _norm_domain(url: str) -> str:
    if not url:
        return ""
    u = url if "://" in url else "https://" + url
    host = urllib.parse.urlparse(u).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def _norm_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (name or "").lower())


def classify_theme(text: str, default_theme: str | None = None) -> str | None:
    hay = (text or "").lower()
    if not hay:
        return default_theme
    best_theme = None
    best_score = 0
    for theme_id, patterns in _THEME_KEYWORDS.items():
        score = sum(1 for pat in patterns if re.search(pat, hay, flags=re.IGNORECASE))
        if score > best_score:
            best_score = score
            best_theme = theme_id
    return best_theme or default_theme


def classify_signal_type(text: str, is_academic: bool = False) -> str:
    if is_academic:
        return "publication"
    hay = (text or "").lower()
    for sig_type, patterns in _SIGNAL_RULES:
        for pat in patterns:
            if re.search(pat, hay, flags=re.IGNORECASE):
                return sig_type
    return "weak_signal"


def extract_funding_hint(title: str) -> tuple[str | None, float | None]:
    """Başlıktan yaklaşık yatırım turu ve USD tutarı çıkarır."""
    t = title or ""
    round_name = None
    m_round = re.search(r"\b(Pre-Seed|Seed|Series\s+[A-E]|Grant|Post[- ]IPO)\b", t, re.IGNORECASE)
    if m_round:
        round_name = m_round.group(1).strip().title()
    amount_usd = None
    m_amt = re.search(r"(?:US\$|\$|USD\s*)\s*(\d+(?:[.,]\d+)?)\s*(B|bn|billion|M|mn|million|K|thousand)\b", t, re.IGNORECASE)
    if m_amt:
        try:
            val = float(m_amt.group(1).replace(",", "."))
            unit = m_amt.group(2).lower()
            if unit.startswith("b"):
                amount_usd = val * 1_000_000_000.0
            elif unit.startswith("m"):
                amount_usd = val * 1_000_000.0
            elif unit.startswith("k") or unit.startswith("t"):
                amount_usd = val * 1_000.0
        except Exception:
            pass
    return round_name, amount_usd


def _extract_json_from_atlas_html(html_path: Path) -> dict:
    txt = html_path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'<script[^>]+id=["\']data["\'][^>]*>(.*?)</script>', txt, re.S | re.IGNORECASE)
    if not m:
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", txt, re.S | re.IGNORECASE)
        for s in scripts:
            s_strip = s.strip()
            if s_strip.startswith("{"):
                return json.loads(s_strip)
        raise ValueError(f"Atlas JSON verisi bulunamadı: {html_path}")
    return json.loads(m.group(1))


def import_from_atls_html(atls_dir: Path | None = None) -> dict:
    """
    `atls/atlas_radar_team.html` ve `atls/atlas_radar_public.html` dosyalarındaki tüm
    veriyi okur, `public` / `licensed` görünürlük etiketlerini işler ve `data/atlas_data.json`
    olarak kaydeder.
    """
    src_dir = Path(atls_dir) if atls_dir else ATLS_DIR
    team_path = src_dir / "atlas_radar_team.html"
    pub_path = src_dir / "atlas_radar_public.html"
    if not team_path.exists():
        raise FileNotFoundError(f"Atlas team dosyası bulunamadı: {team_path}")

    team_data = _extract_json_from_atlas_html(team_path)
    pub_data = _extract_json_from_atlas_html(pub_path) if pub_path.exists() else {"companies": [], "rounds": []}

    pub_comp_names = {_norm_name(c.get("name", "")) for c in (pub_data.get("companies") or []) if c.get("name")}
    pub_round_keys = {
        (r.get("date") or "", _norm_name(r.get("company", "")), (r.get("round") or "").lower())
        for r in (pub_data.get("rounds") or [])
    }

    companies = []
    for c in team_data.get("companies") or []:
        rec = dict(c)
        is_pub = _norm_name(rec.get("name", "")) in pub_comp_names
        rec["public"] = bool(is_pub)
        rec["licensed"] = not bool(is_pub)
        companies.append(rec)

    rounds = []
    for r in team_data.get("rounds") or []:
        rec = dict(r)
        key = (rec.get("date") or "", _norm_name(rec.get("company", "")), (rec.get("round") or "").lower())
        is_pub = bool(rec.get("url")) or (key in pub_round_keys)
        rec["public"] = bool(is_pub)
        rec["licensed"] = not bool(is_pub)
        rounds.append(rec)

    out = {
        "generated_at": team_data.get("generated_at") or dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "title": team_data.get("title") or "Atlas Radar",
        "subtitle": team_data.get("subtitle") or "Endüstriyel dekarbonizasyon: haberler, şirketler, maliyet ve mevzuat",
        "themes": team_data.get("themes") or list(THEMES),
        "news": list(team_data.get("news") or []),
        "companies": companies,
        "rounds": rounds,
        "benchmarks": list(team_data.get("benchmarks") or []),
        "regulations": list(team_data.get("regulations") or []),
        "publishers": sorted(list(set(team_data.get("publishers") or []))),
    }
    with LOCK:
        _atomik_yaz(ATLAS_DATA_JSON, out)
    return out


def load_atlas_data() -> dict:
    with LOCK:
        if ATLAS_DATA_JSON.exists():
            try:
                return json.loads(ATLAS_DATA_JSON.read_text(encoding="utf-8"))
            except Exception:
                pass
        if (ATLS_DIR / "atlas_radar_team.html").exists():
            try:
                return import_from_atls_html(ATLS_DIR)
            except Exception:
                pass
        return {
            "generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "title": "Atlas Radar",
            "subtitle": "Endüstriyel dekarbonizasyon: haberler, şirketler, maliyet ve mevzuat",
            "themes": list(THEMES),
            "news": [],
            "companies": [],
            "rounds": [],
            "benchmarks": [],
            "regulations": [],
            "publishers": [],
        }


def get_atlas_view(profile: str = "team") -> dict:
    """Seçilen profil (`team` veya `public`) kurallarına göre filtrelenmiş Atlas veri görüntüsü döner."""
    prof = "public" if str(profile).lower() == "public" else "team"
    data = load_atlas_data()
    if prof == "public":
        companies = [dict(c) for c in data.get("companies", []) if c.get("public") and not c.get("licensed")]
        rounds = [dict(r) for r in data.get("rounds", []) if r.get("public") and not r.get("licensed")]
        prof_meta = {"id": "public", "label": "Dış paylaşım", "licensed": False}
    else:
        companies = [dict(c) for c in data.get("companies", [])]
        rounds = [dict(r) for r in data.get("rounds", [])]
        prof_meta = {"id": "team", "label": "Ekip içi", "licensed": True}

    return {
        "generated_at": data.get("generated_at", ""),
        "title": data.get("title", "Atlas Radar"),
        "subtitle": data.get("subtitle", ""),
        "profile": prof_meta,
        "themes": data.get("themes") or list(THEMES),
        "news": data.get("news", []),
        "companies": companies,
        "rounds": rounds,
        "benchmarks": data.get("benchmarks", []),
        "regulations": data.get("regulations", []),
        "publishers": data.get("publishers", []),
    }


def _parse_pubdate(raw_date: str) -> str:
    today_s = dt.date.today().isoformat()
    s = (raw_date or "").strip()
    if not s:
        return today_s
    parsed_s = ""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        parsed_s = m.group(1)
    else:
        for fmt in ("%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S GMT", "%d %b %Y %H:%M:%S %z"):
            try:
                parsed_s = dt.datetime.strptime(s[:31].strip(), fmt).date().isoformat()
                break
            except Exception:
                continue
    if not parsed_s:
        return today_s
    return min(parsed_s, today_s)


def _tag_name(e: ET.Element) -> str:
    return e.tag.rsplit("}", 1)[-1].lower()


def _match_company(title: str, known_companies: list[dict]) -> str | None:
    low_title = (title or "").lower()
    for c in known_companies:
        cname = c.get("name", "")
        if len(cname) >= 4 and re.search(r"\b" + re.escape(cname.lower()) + r"\b", low_title):
            return cname
    return None


def _fetch_single_rss(feed: dict, known_companies: list[dict], ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    url = feed["url"]
    if url_kontrol_fn is not None:
        ok, neden = url_kontrol_fn(url)
        if not ok:
            return {"ad": feed["ad"], "channel": "rss", "ok": False, "error": neden, "items": [], "filtered_out": 0}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/rss+xml, application/atom+xml, text/xml, */*"})
        opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
        with opener.open(req, timeout=8) as resp:
            raw = resp.read(2_500_000)
        root = ET.fromstring(raw)
    except Exception as e:
        return {"ad": feed["ad"], "channel": "rss", "ok": False, "error": str(e)[:120], "items": [], "filtered_out": 0}

    is_specialist = bool(feed.get("specialist", False))
    items = []
    filtered_out = 0
    scanned = 0
    for elem in root.iter():
        if _tag_name(elem) not in ("item", "entry"):
            continue
        scanned += 1
        if scanned > 120:
            break
        fields = {_tag_name(c): c for c in elem}
        title = (fields["title"].text or "").strip() if "title" in fields else ""
        if not title:
            continue
        link = ""
        if "link" in fields:
            link = (fields["link"].text or "").strip() or fields["link"].attrib.get("href", "")
        desc_el = fields.get("description")
        if desc_el is None:
            desc_el = fields.get("summary")
        if desc_el is None:
            desc_el = fields.get("content")
        desc = re.sub(r"<[^>]+>", " ", (desc_el.text or "") if desc_el is not None else "")
        desc = re.sub(r"\s+", " ", desc).strip()[:300]
        raw_dt = ""
        for k in ("pubdate", "published", "updated"):
            if k in fields and fields[k].text:
                raw_dt = fields[k].text.strip()
                break
        date_iso = _parse_pubdate(raw_dt)
        combined = f"{title} {desc}"
        matched_co = _match_company(title, known_companies)

        # Genel yayınlarda tüketici/EV/akıllı telefon vb. konu dışı gürültüyü ele
        if not is_specialist and not matched_co and _NOISE_EXCLUDE_RE.search(combined):
            filtered_out += 1
            continue

        theme = classify_theme(combined, feed.get("default_theme") if is_specialist else None)
        if not is_specialist and theme is None and matched_co is None:
            filtered_out += 1
            continue

        sig_type = classify_signal_type(combined)
        items.append({
            "date": date_iso,
            "type": sig_type,
            "theme": theme,
            "title": title,
            "company": matched_co,
            "publisher": feed["ad"],
            "url": link,
        })
        if len(items) >= 25:
            break
    return {"ad": feed["ad"], "channel": "rss", "ok": True, "error": "", "items": items, "filtered_out": filtered_out}


def _fetch_gnews_query(q_obj: dict, known_companies: list[dict], ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    g_url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(q_obj["query"]) + "&hl=en-US&gl=US&ceid=US:en"
    if url_kontrol_fn is not None:
        ok, neden = url_kontrol_fn(g_url)
        if not ok:
            return {"ad": q_obj["label"], "channel": "gnews", "ok": False, "error": neden, "items": [], "filtered_out": 0}
    try:
        req = urllib.request.Request(g_url, headers={"User-Agent": ua})
        opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
        with opener.open(req, timeout=8) as resp:
            root = ET.fromstring(resp.read(1_200_000))
    except Exception as e:
        return {"ad": q_obj["label"], "channel": "gnews", "ok": False, "error": str(e)[:120], "items": [], "filtered_out": 0}

    items = []
    filtered_out = 0
    for elem in root.findall(".//item")[:15]:
        title = (elem.findtext("title") or "").strip()
        if not title:
            continue
        matched_co = _match_company(title, known_companies)
        if not matched_co and _NOISE_EXCLUDE_RE.search(title):
            filtered_out += 1
            continue
        link = (elem.findtext("link") or "").strip()
        src_el = elem.find("source")
        publisher = (src_el.text or q_obj["label"]).strip() if src_el is not None else q_obj["label"]
        date_iso = _parse_pubdate(elem.findtext("pubDate") or "")
        theme = classify_theme(title, q_obj.get("default_theme"))
        sig_type = classify_signal_type(title)
        items.append({
            "date": date_iso,
            "type": sig_type,
            "theme": theme,
            "title": title,
            "company": matched_co,
            "publisher": publisher,
            "url": link,
        })
    return {"ad": q_obj["label"], "channel": "gnews", "ok": True, "error": "", "items": items, "filtered_out": filtered_out}


def _fetch_openalex_query(q_obj: dict, ua: str, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    today_dt = dt.date.today()
    from_dt = (today_dt - dt.timedelta(days=90)).isoformat()
    to_dt = today_dt.isoformat()
    oa_url = (
        "https://api.openalex.org/works?search="
        + urllib.parse.quote(q_obj["query"])
        + f"&filter=from_publication_date:{from_dt},to_publication_date:{to_dt}"
        + "&sort=publication_date:desc&per-page=6"
    )
    if url_kontrol_fn is not None:
        ok, neden = url_kontrol_fn(oa_url)
        if not ok:
            return {"ad": "OpenAlex", "channel": "openalex", "ok": False, "error": neden, "items": [], "filtered_out": 0}
    try:
        req = urllib.request.Request(oa_url, headers={"User-Agent": ua, "Accept": "application/json"})
        opener = urllib.request.build_opener(redirect_handler_cls()) if redirect_handler_cls else urllib.request.build_opener()
        with opener.open(req, timeout=8) as resp:
            data = json.loads(resp.read(500_000).decode("utf-8", errors="replace"))
    except Exception as e:
        return {"ad": "OpenAlex", "channel": "openalex", "ok": False, "error": str(e)[:120], "items": [], "filtered_out": 0}

    items = []
    for w in data.get("results", []):
        title = (w.get("title") or "").strip()
        if not title:
            continue
        date_iso = _parse_pubdate(w.get("publication_date") or "")
        url = w.get("doi") or w.get("id") or ""
        theme = classify_theme(title, q_obj.get("default_theme"))
        items.append({
            "date": date_iso,
            "type": "publication",
            "theme": theme,
            "title": title,
            "company": None,
            "publisher": "Akademik yayın",
            "url": url,
        })
    return {"ad": "OpenAlex", "channel": "openalex", "ok": True, "error": "", "items": items, "filtered_out": 0}


def refresh_atlas_live(ua: str = DEFAULT_UA, url_kontrol_fn=None, redirect_handler_cls=None) -> dict:
    """
    Atlas'ın 19 doğrulanmış RSS akışını, 14 Google News sorgusunu ve 5 OpenAlex akademik
    akışını paralel olarak sorgular; konu dışı gürültüyü ve 365 günden eski/gelecek tarihli
    kayıtları filtreleyerek `atlas_data.json` üzerine tekilleştirip ekler.
    """
    data = load_atlas_data()
    known_companies = data.get("companies", [])

    tasks = []
    with ThreadPoolExecutor(max_workers=10, thread_name_prefix="atlas-feed") as pool:
        rss_futs = [pool.submit(_fetch_single_rss, f, known_companies, ua, url_kontrol_fn, redirect_handler_cls) for f in ATLAS_RSS_FEEDS]
        gn_futs = [pool.submit(_fetch_gnews_query, q, known_companies, ua, url_kontrol_fn, redirect_handler_cls) for q in ATLAS_GNEWS_QUERIES]
        oa_futs = [pool.submit(_fetch_openalex_query, q, ua, url_kontrol_fn, redirect_handler_cls) for q in ATLAS_OPENALEX_QUERIES]
        for fut in rss_futs + gn_futs + oa_futs:
            try:
                tasks.append(fut.result(timeout=14))
            except Exception as e:
                tasks.append({"ad": "Kaynak", "channel": "other", "ok": False, "error": str(e)[:100], "items": [], "filtered_out": 0})

    existing_urls = {re.sub(r"https?://(www\.)?", "", (n.get("url") or "")).rstrip("/").lower() for n in data.get("news", []) if n.get("url")}
    existing_titles = {re.sub(r"\s+", " ", (n.get("title") or "").lower())[:70] for n in data.get("news", []) if n.get("title")}

    min_allowed_date = (dt.date.today() - dt.timedelta(days=365)).isoformat()
    added_news = []
    feeds_ok = 0
    filtered_out = 0
    by_theme: dict[str, int] = {}
    by_channel: dict[str, int] = {"rss": 0, "gnews": 0, "openalex": 0}
    errors = []

    for res in tasks:
        if res.get("ok"):
            feeds_ok += 1
        elif res.get("error"):
            errors.append(f"{res['ad']}: {res['error']}")
        filtered_out += int(res.get("filtered_out", 0))
        ch = res.get("channel") or "other"
        for item in res.get("items", []):
            dt_s = item.get("date") or ""
            if dt_s and dt_s < min_allowed_date:
                filtered_out += 1
                continue
            u_norm = re.sub(r"https?://(www\.)?", "", (item.get("url") or "")).rstrip("/").lower()
            t_norm = re.sub(r"\s+", " ", (item.get("title") or "").lower())[:70]
            if (u_norm and u_norm in existing_urls) or (t_norm and t_norm in existing_titles):
                continue
            if u_norm:
                existing_urls.add(u_norm)
            if t_norm:
                existing_titles.add(t_norm)
            added_news.append(item)
            th_key = item.get("theme") or "diger"
            by_theme[th_key] = by_theme.get(th_key, 0) + 1
            if ch in by_channel:
                by_channel[ch] += 1

    with LOCK:
        cur = load_atlas_data()
        merged_news = added_news + list(cur.get("news", []))
        merged_news.sort(key=lambda x: x.get("date") or "", reverse=True)
        cur["news"] = merged_news[:2000]
        pubs = set(cur.get("publishers") or [])
        for n in added_news:
            if n.get("publisher"):
                pubs.add(n["publisher"])
        cur["publishers"] = sorted(pubs, key=str.lower)
        cur["generated_at"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        _atomik_yaz(ATLAS_DATA_JSON, cur)

    return {
        "ok": True,
        "added_news": len(added_news),
        "filtered_out": filtered_out,
        "by_theme": by_theme,
        "by_channel": by_channel,
        "feeds_ok": feeds_ok,
        "feeds_total": len(tasks),
        "total_news": len(cur["news"]),
        "generated_at": cur["generated_at"],
        "errors": errors[:10],
    }


def save_benchmark_item(
    group_name: str,
    item_dict: dict,
    unit: str | None = None,
    scale_max: float | None = None,
    threshold: dict | None = None,
) -> dict:
    group_name = (group_name or "").strip()
    item_name = (item_dict.get("name") or "").strip()
    if not group_name or not item_name:
        raise ValueError("Grup adı ve gösterge adı zorunludur.")
    low = float(item_dict.get("low", 0))
    high = float(item_dict.get("high", low))
    if high < low:
        low, high = high, low

    clean_item = {
        "name": item_name,
        "low": low,
        "high": high,
        "as_of": (item_dict.get("as_of") or str(dt.date.today().year)).strip(),
        "source": (item_dict.get("source") or "Kullanıcı doğrulaması").strip(),
        "confidence": item_dict.get("confidence") if item_dict.get("confidence") in ("high", "medium", "low") else "medium",
    }
    if item_dict.get("note"):
        clean_item["note"] = str(item_dict["note"]).strip()

    with LOCK:
        data = load_atlas_data()
        bms = list(data.get("benchmarks") or [])
        grp = next((g for g in bms if g.get("group", "").lower() == group_name.lower()), None)
        if grp is None:
            grp = {
                "group": group_name,
                "unit": (unit or "USD").strip(),
                "scale_max": float(scale_max) if scale_max else max(1.0, high * 1.25),
                "items": [clean_item],
            }
            if threshold and threshold.get("value") is not None:
                grp["threshold"] = {"value": float(threshold["value"]), "label": str(threshold.get("label") or "Eşik")}
            bms.append(grp)
        else:
            if unit:
                grp["unit"] = unit.strip()
            if scale_max:
                grp["scale_max"] = float(scale_max)
            if threshold and threshold.get("value") is not None:
                grp["threshold"] = {"value": float(threshold["value"]), "label": str(threshold.get("label") or "Eşik")}
            items = grp.setdefault("items", [])
            idx = next((i for i, x in enumerate(items) if x.get("name", "").lower() == item_name.lower()), -1)
            if idx >= 0:
                items[idx] = clean_item
            else:
                items.append(clean_item)
            if grp.get("scale_max", 0) < high:
                grp["scale_max"] = round(high * 1.15, 2)
        data["benchmarks"] = bms
        data["generated_at"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        _atomik_yaz(ATLAS_DATA_JSON, data)
    return grp


def save_regulation(reg_dict: dict) -> dict:
    name = (reg_dict.get("name") or "").strip()
    if not name:
        raise ValueError("Mevzuat adı zorunludur.")
    reg_id = (reg_dict.get("id") or re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_"))[:40]
    status = reg_dict.get("status")
    if status not in ("in_force", "adopted", "phasing_in", "pilot", "sunset"):
        status = "phasing_in"
    milestones = []
    for m in reg_dict.get("milestones") or []:
        if isinstance(m, dict) and (m.get("date") or m.get("text")):
            milestones.append({"date": str(m.get("date") or "").strip(), "text": str(m.get("text") or "").strip()})

    clean_reg = {
        "id": reg_id,
        "name": name,
        "region": (reg_dict.get("region") or "AB").strip(),
        "status": status,
        "threshold": (reg_dict.get("threshold") or "").strip(),
        "summary": (reg_dict.get("summary") or "").strip(),
        "milestones": milestones,
        "url": (reg_dict.get("url") or "").strip(),
        "last_checked": (reg_dict.get("last_checked") or dt.date.today().strftime("%Y-%m")).strip(),
    }
    if reg_dict.get("verify"):
        clean_reg["verify"] = True

    with LOCK:
        data = load_atlas_data()
        regs = list(data.get("regulations") or [])
        idx = next((i for i, r in enumerate(regs) if r.get("id") == reg_id or r.get("name", "").lower() == name.lower()), -1)
        if idx >= 0:
            regs[idx] = clean_reg
        else:
            regs.insert(0, clean_reg)
        data["regulations"] = regs
        data["generated_at"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        _atomik_yaz(ATLAS_DATA_JSON, data)
    return clean_reg


def lookup_company_in_atlas(name: str = "", url: str = "") -> dict | None:
    """Startup Radar Studio & Keşif için şirket adı/domain üzerinden Atlas şirket/fon/haber eşleşmesi bulur."""
    n_name = _norm_name(name)
    n_dom = _norm_domain(url)
    if not n_name and not n_dom:
        return None
    data = load_atlas_data()
    matched_co = None
    for c in data.get("companies", []):
        cn = _norm_name(c.get("name", ""))
        cd = _norm_domain(c.get("website") or "")
        if (n_dom and cd and n_dom == cd) or (n_name and cn and (n_name == cn or (len(n_name) >= 5 and (n_name in cn or cn in n_name)))):
            matched_co = c
            break

    target_name = _norm_name(matched_co["name"]) if matched_co else n_name
    matched_rounds = [
        r for r in data.get("rounds", [])
        if target_name and (_norm_name(r.get("company", "")) == target_name)
    ]
    matched_rounds.sort(key=lambda x: x.get("date") or "", reverse=True)

    matched_news = [
        n for n in data.get("news", [])
        if (target_name and _norm_name(n.get("company") or "") == target_name)
        or (matched_co and len(matched_co.get("name", "")) >= 5 and matched_co["name"].lower() in (n.get("title") or "").lower())
    ][:8]

    if not matched_co and not matched_rounds and not matched_news:
        return None

    total_usd = (matched_co or {}).get("total_funding_usd")
    if not total_usd and matched_rounds:
        summed = sum(float(r.get("amount_usd") or 0) for r in matched_rounds)
        total_usd = summed if summed > 0 else None

    investors: list[str] = []
    for r in matched_rounds:
        for inv_field in (r.get("leads") or "", r.get("investors") or ""):
            for part in inv_field.split(","):
                p = part.strip()
                if p and p not in investors:
                    investors.append(p)

    latest_round = (matched_co or {}).get("latest_round") or (matched_rounds[0].get("round") if matched_rounds else None)
    latest_date = (matched_co or {}).get("latest_round_date") or (matched_rounds[0].get("date") if matched_rounds else None)
    theme_id = (matched_co or {}).get("theme") or (matched_rounds[0].get("theme") if matched_rounds else None)

    return {
        "company": matched_co or {"name": name, "theme": theme_id, "website": url},
        "theme": theme_id,
        "rounds": matched_rounds,
        "recent_news": matched_news,
        "total_funding_usd": total_usd,
        "latest_round": latest_round,
        "latest_round_date": latest_date,
        "investors": investors[:10],
    }


_STANDALONE_CSS = """:root{--bg:#f6f6f3;--card:#fff;--ink:#141413;--ink2:#52514e;--muted:#898781;--line:#e4e3dd;--accent:#1f5fb8;--accent-soft:#e6eefb;
--t0:#2a78d6;--t1:#eb6834;--t2:#1baf7a;--t3:#eda100;--t4:#e87ba4;--t5:#6250d6;--tx:#a3a29b;
--good:#0c7a0c;--warn:#a86a00;--bad:#b3261e;--hero1:#0f2d5c;--hero2:#1f5fb8}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#121211;--card:#1c1c1a;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e87;--line:#2e2d2a;--accent:#6ea6f2;--accent-soft:#1b2a44;
--t0:#3987e5;--t1:#d95926;--t2:#199e70;--t3:#c98500;--t4:#d55181;--t5:#9085e9;--tx:#6f6e68;--good:#3fbf3f;--warn:#e2a336;--bad:#f0706a;--hero1:#0b1f40;--hero2:#17468a}}
:root[data-theme=dark]{--bg:#121211;--card:#1c1c1a;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e87;--line:#2e2d2a;--accent:#6ea6f2;--accent-soft:#1b2a44;
--t0:#3987e5;--t1:#d95926;--t2:#199e70;--t3:#c98500;--t4:#d55181;--t5:#9085e9;--tx:#6f6e68;--good:#3fbf3f;--warn:#e2a336;--bad:#f0706a;--hero1:#0b1f40;--hero2:#17468a}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.hero{background:linear-gradient(120deg,var(--hero1),var(--hero2));color:#fff;padding:28px 16px 26px}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
.hero .wrap{padding:0}.hero h1{margin:0;font-size:clamp(24px,4vw,34px);letter-spacing:-.01em}
.hero p{margin:6px 0 0;opacity:.88;max-width:60ch}
.hero .meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px;font-size:12.5px}
.pill{display:inline-flex;align-items:center;gap:6px;padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.16);white-space:nowrap}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.tbtn{border:1px solid rgba(255,255,255,.35);background:none;color:#fff;border-radius:8px;padding:6px 10px;cursor:pointer;font:inherit;font-size:13px}
nav{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--line)}
nav .wrap{display:flex;gap:4px;overflow-x:auto;padding-top:8px;padding-bottom:8px}
nav button{border:0;background:none;color:var(--ink2);padding:8px 14px;border-radius:8px;cursor:pointer;font:inherit;white-space:nowrap}
nav button.on{background:var(--accent);color:#fff;font-weight:600}nav button:hover:not(.on){background:var(--accent-soft);color:var(--ink)}
main{padding:16px 0 40px}section{display:none}section.on{display:block}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.kpi .v{font-size:28px;font-weight:700;letter-spacing:-.02em}.kpi .l{color:var(--ink2);font-size:13px}.kpi .d{color:var(--muted);font-size:12px;margin-top:2px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-top:14px}
.card h2{font-size:16px;margin:0 0 4px}.card .sub{color:var(--muted);font-size:13px;margin:0 0 12px}
.grid2{display:grid;grid-template-columns:1.4fr 1fr;gap:14px}@media(max-width:860px){.grid2{grid-template-columns:1fr}}
.tools{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
input,select{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);min-width:0}
input[type=search]{flex:1 1 220px}.count{color:var(--muted);font-size:13px;margin-left:auto}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chip{border:1px solid var(--line);background:var(--card);color:var(--ink2);border-radius:999px;padding:4px 11px;cursor:pointer;font:inherit;font-size:13px}
.chip.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:1px}
.news{display:grid;gap:10px}.item{display:grid;grid-template-columns:86px 1fr;gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.item:first-child{border-top:0}.item time{color:var(--muted);font-size:12.5px;font-variant-numeric:tabular-nums;padding-top:2px}
.item h3{margin:0;font-size:15px;font-weight:600;line-height:1.35}.item .m{margin-top:4px;font-size:12.5px;color:var(--ink2);display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.tag{border:1px solid var(--line);border-radius:6px;padding:0 7px;font-size:12px;color:var(--ink2);white-space:nowrap}
@media(max-width:560px){.item{grid-template-columns:1fr;gap:2px}}
.tblwrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--ink2);font-weight:600;white-space:nowrap;cursor:pointer;user-select:none}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tbody tr:hover td{background:var(--accent-soft)}td .desc{color:var(--ink2);font-size:12.5px;max-width:52ch}
.cmp{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}.cmp .c{border:1px solid var(--line);border-radius:12px;padding:12px}
.cmp dl{margin:8px 0 0;display:grid;grid-template-columns:auto 1fr;gap:3px 10px;font-size:13px}.cmp dt{color:var(--muted)}.cmp dd{margin:0}
.bm{display:grid;grid-template-columns:minmax(150px,280px) 1fr 108px;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.bm:first-of-type{border-top:0}.bm .nm{font-size:14px}.bm .src{color:var(--muted);font-size:12px}
.track{position:relative;height:16px;background:var(--bg);border-radius:8px}.track .r{position:absolute;top:3px;height:10px;border-radius:5px;background:var(--t0);min-width:4px}
.track .th{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--bad)}
.bm .val{text-align:right;font-variant-numeric:tabular-nums;font-size:13.5px;white-space:nowrap}
.conf{font-size:11.5px;border-radius:6px;padding:0 6px;border:1px solid var(--line);color:var(--ink2);margin-left:6px;white-space:nowrap}
@media(max-width:640px){.bm{grid-template-columns:1fr 96px}.bm .track{grid-column:1/-1;order:3}}
.regs{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px;margin-top:14px}.reg{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
.reg h3{margin:6px 0 4px;font-size:16px}.reg .thr{font-weight:600;margin:8px 0 6px}.reg ul{margin:8px 0 0;padding-left:18px;font-size:13.5px;color:var(--ink2)}
.st{display:inline-block;border-radius:999px;padding:1px 10px;font-size:12px;font-weight:600;border:1px solid currentColor}
.st.in_force{color:var(--good)}.st.adopted,.st.phasing_in{color:var(--accent)}.st.pilot{color:var(--warn)}.st.sunset{color:var(--bad)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;color:var(--ink2);margin-top:8px}
.hb{display:grid;grid-template-columns:150px 1fr 44px;gap:8px;align-items:center;margin:6px 0;font-size:13.5px}.hb .t{height:12px;background:var(--bg);border-radius:6px;overflow:hidden}.hb .t i{display:block;height:100%;background:var(--t0);border-radius:6px}
.hb .n{text-align:right;font-variant-numeric:tabular-nums;color:var(--ink2)}
svg text{fill:var(--muted);font-size:11px}.empty{color:var(--muted);padding:18px 0;text-align:center}
.more{display:block;margin:12px auto 0;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:8px 16px;cursor:pointer;font:inherit}
footer{color:var(--muted);font-size:12.5px;text-align:center;padding:10px 16px 34px;max-width:80ch;margin:0 auto}
.note{background:var(--accent-soft);border-radius:10px;padding:10px 12px;font-size:13.5px;margin-top:12px}"""

_STANDALONE_JS = r""""use strict";
const D=JSON.parse(document.getElementById("data").textContent);
const $=(s,e=document)=>e.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const TH={},THC={};D.themes.forEach((t,i)=>{TH[t.id]=t;THC[t.id]=`var(--t${i%6})`});
const tl=id=>TH[id]?TH[id].label:"Diğer",tc=id=>TH[id]?THC[id]:"var(--tx)";
const TYPES={funding:"Fonlama",facility_opening:"Tesis",customer_announcement:"Müşteri / anlaşma",publication:"Yayın",regulatory_signal:"Mevzuat",
 partnership:"Ortaklık",weak_signal:"Erken sinyal",pilot:"Pilot",government_grant:"Hibe",commercial_deployment:"Ticari kurulum",patent:"Patent"};
const ty=t=>TYPES[t]||t||"Haber";
const nf1=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:1}),nf2=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:2});
const num=v=>(Math.abs(v)<10?nf2:nf1).format(v);
const usd=v=>{if(v==null||v===""||isNaN(v))return"—";v=+v;const a=Math.abs(v);
 return a>=1e9?`${num(v/1e9)} mlr $`:a>=1e6?`${num(v/1e6)} mn $`:a>=1e3?`${num(Math.round(v/1e3))} bin $`:`${num(v)} $`};
const dt=d=>d?d.slice(8,10)+"."+d.slice(5,7)+"."+d.slice(0,4):"—";
const link=(u,t)=>u&&/^https?:\/\//.test(u)?`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(t)}</a>`:esc(t);
const themeDot=id=>`<span><i class="dot" style="background:${tc(id)}"></i>${esc(tl(id))}</span>`;
const todayIso=new Date().toISOString().slice(0,10);
const lastDate=D.news.reduce((m,n)=>n.date&&n.date>m&&n.date<=todayIso?n.date:m,"");
const ref=lastDate?new Date(lastDate):new Date();
const daysAgo=n=>{const d=new Date(ref);d.setDate(d.getDate()-n);return d.toISOString().slice(0,10)};
const STL={in_force:"Yürürlükte",adopted:"Kabul edildi",phasing_in:"Kademeli geçiş",pilot:"Pilot",sunset:"Sona eriyor"};
const CONF={high:"birincil kaynak",medium:"dolaylı kaynak",low:"ikincil kaynak"};

$("#ttl").textContent=D.title;$("#sub").textContent=D.subtitle;
$("#meta").innerHTML=`<span class="pill">Güncelleme: ${esc(D.generated_at)}</span><span class="pill">${D.news.length} haber · ${D.publishers.length} yayın</span><span class="pill">${esc(D.profile.label)}</span>`;
$("#foot").innerHTML=`${D.profile.licensed?"Bu sürüm kamuya açık kaynaklara ek olarak lisanslı veri sağlayıcı verisi içerir; kuruluş dışına gönderilmemelidir.":"Bu sayfa yalnızca kamuya açık kaynaklardan derlenmiştir."} Başlıklar ilgili yayınlara aittir; bağlantılar özgün kaynağa gider. Göstergeler tarihli anlık görüntülerdir ve yatırım tavsiyesi değildir.`;
$("#thm").onclick=()=>{const r=document.documentElement,dark=r.dataset.theme?r.dataset.theme==="dark":matchMedia("(prefers-color-scheme:dark)").matches;r.dataset.theme=dark?"light":"dark"};

function stacked(el,rows,title){
 const xsAll=[...new Set(rows.map(r=>r.m))].sort(),xs=xsAll.slice(-12),ids=D.themes.map(t=>t.id).concat(["_"]);
 const agg={};rows.forEach(r=>{const t=TH[r.theme]?r.theme:"_";(agg[r.m]=agg[r.m]||{})[t]=(agg[r.m][t]||0)+1});
 const tot=xs.map(k=>ids.reduce((s,t)=>s+(agg[k][t]||0),0)),max=Math.max(1,...tot);
 const W=720,H=230,P={l:34,b:26,t:8},plotW=W-P.l-12,bw=plotW/Math.max(1,xs.length),w=Math.max(6,Math.min(28,bw*0.66));
 const step=Math.max(1,Math.ceil((xs.length*46)/plotW)),lastCx=P.l+(xs.length-1)*bw+bw/2;
 let s=`<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${esc(title)}">`;
 for(let i=0;i<=3;i++){const y=P.t+(H-P.t-P.b)*(1-i/3);s+=`<line x1="${P.l}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--line)"/><text x="${P.l-6}" y="${y+4}" text-anchor="end">${Math.round(max*i/3)}</text>`}
 xs.forEach((k,i)=>{let base=0;const cx=P.l+i*bw+bw/2;ids.forEach(t=>{const v=agg[k][t]||0;if(!v)return;const h=(H-P.t-P.b)*v/max;
  s+=`<rect x="${cx-w/2}" y="${H-P.b-base-h}" width="${w}" height="${Math.max(1,h-2)}" rx="2" fill="${t==="_"?"var(--tx)":THC[t]}"><title>${esc(k)} · ${esc(t==="_"?"Diğer":TH[t].label)}: ${v}</title></rect>`;base+=h});
  const isLast=i===xs.length-1,showLbl=isLast||(i%step===0&&(lastCx-cx)>=36);
  if(showLbl)s+=`<text x="${cx}" y="${H-8}" text-anchor="middle">${esc(k.slice(5)+"/"+k.slice(2,4))}</text>`});
 el.innerHTML=s+"</svg>"+`<div class="legend">${D.themes.map(t=>`<span><i class="dot" style="background:${THC[t.id]}"></i>${esc(t.label)}</span>`).join("")}<span><i class="dot" style="background:var(--tx)"></i>Diğer</span></div>`;
}
function hbars(el,items){const max=Math.max(1,...items.map(i=>i.v));
 el.innerHTML=items.map(i=>`<div class="hb"><span>${esc(i.l)}</span><div class="t"><i style="width:${100*i.v/max}%"></i></div><span class="n">${i.v}</span></div>`).join("")}
function newsItem(n){return `<div class="item"><time datetime="${esc(n.date)}">${dt(n.date)}</time><div><h3>${link(n.url,n.title)}</h3>
 <div class="m">${themeDot(n.theme)}<span class="tag">${esc(ty(n.type))}</span>${n.company?`<span>${esc(n.company)}</span>`:""}<span>${esc(n.publisher)}</span></div></div></div>`}

function pageOverview(el){
 const d30=daysAgo(30),n30=D.news.filter(n=>n.date>=d30),f30=n30.filter(n=>n.type==="funding");
 const r12=D.rounds.filter(r=>r.date>=daysAgo(365));
 el.innerHTML=`<div class="kpis">
  <div class="kpi"><div class="v">${n30.length}</div><div class="l">Son 30 günde haber</div><div class="d">${dt(d30)} sonrası</div></div>
  <div class="kpi"><div class="v">${f30.length}</div><div class="l">Fonlama haberi</div><div class="d">son 30 gün</div></div>
  <div class="kpi"><div class="v">${r12.length}</div><div class="l">Fonlama turu</div><div class="d">son 12 ay · ${usd(r12.reduce((s,r)=>s+(+r.amount_usd||0),0))}</div></div>
  <div class="kpi"><div class="v">${D.companies.length}</div><div class="l">Şirket profili</div><div class="d">kamuya açık bilgiler</div></div>
  <div class="kpi"><div class="v">${D.regulations.length}</div><div class="l">Takip edilen mevzuat</div><div class="d">AB, küresel, Türkiye</div></div></div>
  <div class="grid2"><div class="card"><h2>Aylık haber akışı</h2><p class="sub">Tema bazında haber sayısı</p><div id="o1"></div></div>
  <div class="card"><h2>Haber türleri</h2><p class="sub">Son 90 gün</p><div id="o2"></div></div></div>
  <div class="card"><h2>Son gelişmeler</h2><p class="sub">En yeni 8 başlık</p><div class="news" id="o3"></div></div>
  <div class="card"><h2>Yaklaşan mevzuat tarihleri</h2><p class="sub">Önümüzdeki dönemde yürürlüğe girecek adımlar</p><div id="o4"></div></div>`;
 stacked($("#o1",el),D.news.filter(n=>n.date).map(n=>({m:n.date.slice(0,7),theme:n.theme})),"Aylık haber sayısı");
 const c={};D.news.filter(n=>n.date>=daysAgo(90)).forEach(n=>c[n.type]=(c[n.type]||0)+1);
 hbars($("#o2",el),Object.entries(c).sort((a,b)=>b[1]-a[1]).slice(0,7).map(([k,v])=>({l:ty(k),v})));
 $("#o3",el).innerHTML=D.news.slice(0,8).map(newsItem).join("")||`<div class="empty">Haber yok</div>`;
 const today=new Date().toISOString().slice(0,10);
 const up=D.regulations.flatMap(r=>(r.milestones||[]).map(m=>({...m,reg:r.name}))).filter(m=>m.date>=today).sort((a,b)=>a.date<b.date?-1:1).slice(0,6);
 $("#o4",el).innerHTML=up.map(m=>`<div class="item"><time>${dt(m.date)}</time><div><h3>${esc(m.text)}</h3><div class="m">${esc(m.reg)}</div></div></div>`).join("")||`<div class="empty">Yaklaşan tarih yok</div>`;
}

function pageNews(el){
 let q="",th="",tp="",shown=40;
 const types=[...new Set(D.news.map(n=>n.type))].sort((a,b)=>ty(a).localeCompare(ty(b),"tr"));
 el.innerHTML=`<div class="card"><div class="tools"><input type="search" placeholder="Başlık, şirket veya yayın ara…" aria-label="Haber ara">
  <select aria-label="Haber türü"><option value="">Tüm türler</option>${types.map(t=>`<option value="${esc(t)}">${esc(ty(t))}</option>`).join("")}</select><span class="count"></span></div>
  <div class="chips" role="group" aria-label="Tema"><button class="chip on" data-t="">Tümü</button>${D.themes.map(t=>`<button class="chip" data-t="${esc(t.id)}"><i class="dot" style="background:${THC[t.id]}"></i>${esc(t.label)}</button>`).join("")}</div>
  <div class="news" id="nl" style="margin-top:8px"></div><button class="more">Daha fazla göster</button></div>`;
 const list=$("#nl",el),cnt=$(".count",el),more=$(".more",el);
 function draw(){const r=D.news.filter(n=>(!th||n.theme===th)&&(!tp||n.type===tp)&&(!q||(n.title+" "+(n.company||"")+" "+n.publisher).toLowerCase().includes(q)));
  list.innerHTML=r.slice(0,shown).map(newsItem).join("")||`<div class="empty">Bu filtrelere uyan haber yok</div>`;cnt.textContent=`${r.length} haber`;more.style.display=r.length>shown?"block":"none"}
 $("input",el).oninput=e=>{q=e.target.value.trim().toLowerCase();shown=40;draw()};
 $("select",el).onchange=e=>{tp=e.target.value;shown=40;draw()};
 el.querySelectorAll(".chip").forEach(b=>b.onclick=()=>{el.querySelectorAll(".chip").forEach(x=>x.classList.remove("on"));b.classList.add("on");th=b.dataset.t;shown=40;draw()});
 more.onclick=()=>{shown+=40;draw()};draw();
}

function table(el,rows,cols,o={}){
 let key=o.sort||null,dir=o.dir||-1,q="",th="",shown=o.page||50;
 el.innerHTML=`<div class="tools"><input type="search" placeholder="Ara…" aria-label="Tabloda ara"><select aria-label="Tema"><option value="">Tüm temalar</option>${D.themes.map(t=>`<option value="${esc(t.id)}">${esc(t.label)}</option>`).join("")}</select><span class="count"></span></div>
  <div class="tblwrap"><table><thead></thead><tbody></tbody></table></div><button class="more">Daha fazla göster</button>`;
 const thead=$("thead",el),tbody=$("tbody",el),cnt=$(".count",el),more=$(".more",el);
 function draw(){let r=rows.filter(x=>(!th||x.theme===th)&&(!q||cols.some(c=>String(x[c.k]??"").toLowerCase().includes(q))));
  if(key)r=[...r].sort((a,b)=>{const A=a[key],B=b[key];if(A==null&&B==null)return 0;if(A==null)return 1;if(B==null)return -1;return(A>B?1:A<B?-1:0)*dir});
  thead.innerHTML="<tr>"+cols.map(c=>`<th class="${c.n?"n":""}" data-k="${c.k}" scope="col">${esc(c.l)}${key===c.k?(dir>0?" ▲":" ▼"):""}</th>`).join("")+"</tr>";
  tbody.innerHTML=r.slice(0,shown).map(x=>"<tr>"+cols.map(c=>`<td class="${c.n?"n":""}">${c.f?c.f(x[c.k],x):esc(x[c.k]??"—")}</td>`).join("")+"</tr>").join("")||`<tr><td colspan="${cols.length}" class="empty">Kayıt yok</td></tr>`;
  cnt.textContent=`${r.length} kayıt`;more.style.display=r.length>shown?"block":"none";o.after&&o.after()}
 thead.onclick=e=>{const k=e.target.closest("th")?.dataset.k;if(!k||k==="_")return;dir=key===k?-dir:-1;key=k;draw()};
 $("input",el).oninput=e=>{q=e.target.value.trim().toLowerCase();draw()};$("select",el).onchange=e=>{th=e.target.value;draw()};
 more.onclick=()=>{shown+=o.page||50;draw()};draw();
}

function pageCompanies(el){
 const sel=new Set();
 el.innerHTML=`<div class="card"><h2>Karşılaştır</h2><p class="sub">Tablodan en fazla 4 şirket seçin; kamuya açık bilgileri yan yana görün.</p><div class="cmp" id="cmp"></div></div>
  <div class="card"><h2>Şirketler</h2><p class="sub">Yalnızca kamuya açık kaynaklardan derlenen profil bilgileri</p><div id="ct"></div></div>`;
 const cmp=$("#cmp",el);
 function drawCmp(){const cs=D.companies.filter(c=>sel.has(c.name));
  cmp.innerHTML=cs.map(c=>`<div class="c"><b>${link(c.website,c.name)}</b><div style="margin-top:4px;font-size:13px">${themeDot(c.theme)}</div>
   <dl><dt>Ülke</dt><dd>${esc(c.country||"—")}</dd><dt>Kuruluş</dt><dd>${esc(c.founded||"—")}</dd><dt>Aşama</dt><dd>${esc(c.stage||"—")}</dd>
   <dt>Toplam fon</dt><dd>${usd(c.total_funding_usd)}</dd><dt>Son tur</dt><dd>${esc(c.latest_round||"—")}${c.latest_round_date?` · ${dt(c.latest_round_date)}`:""}</dd></dl>
   <p class="desc" style="font-size:13px;color:var(--ink2);margin:8px 0 0">${esc((c.description||"").slice(0,220))}</p></div>`).join("")||`<div class="empty">Henüz şirket seçilmedi</div>`}
 function bind(){el.querySelectorAll("input[data-c]").forEach(b=>{b.checked=sel.has(b.dataset.c);b.onchange=()=>{if(b.checked){if(sel.size>=4){b.checked=false;return}sel.add(b.dataset.c)}else sel.delete(b.dataset.c);drawCmp()}})}
 table($("#ct",el),D.companies,[{k:"_",l:"Seç",f:(v,x)=>`<input type="checkbox" data-c="${esc(x.name)}" aria-label="${esc(x.name)} karşılaştırmaya ekle">`},
  {k:"name",l:"Şirket",f:(v,x)=>`<b>${link(x.website,v)}</b>${x.description?`<div class="desc">${esc(x.description.slice(0,140))}</div>`:""}`},
  {k:"theme",l:"Tema",f:v=>themeDot(v)},{k:"country",l:"Ülke"},{k:"founded",l:"Kuruluş",n:1},{k:"stage",l:"Aşama"},
  {k:"total_funding_usd",l:"Toplam fon",n:1,f:usd},{k:"latest_round_date",l:"Son tur",f:(v,x)=>v?`${esc(x.latest_round||"")} ${dt(v)}`:"—"}],{sort:"latest_round_date",after:bind});
 drawCmp();
}

function pageFunding(el){
 el.innerHTML=`<div class="card"><h2>Fonlama turları</h2><p class="sub">Kamuya açıklanan turlar; tutar açıklanmadıysa boş bırakılır</p><div id="ft"></div></div>`;
 table($("#ft",el),D.rounds,[{k:"date",l:"Tarih",f:v=>dt(v)},{k:"company",l:"Şirket",f:(v,x)=>`<b>${link(x.url,v)}</b>`},{k:"theme",l:"Tema",f:v=>themeDot(v)},
  {k:"round",l:"Tur"},{k:"amount_usd",l:"Tutar",n:1,f:usd},{k:"leads",l:"Lider yatırımcı"},{k:"investors",l:"Yatırımcılar",f:v=>`<span class="desc">${esc(v||"—")}</span>`}],{sort:"date"});
}

function pageBench(el){
 el.innerHTML=`<div class="note">Aralıklar farklı kaynaklardan derlenmiş, tarihli anlık görüntülerdir. Kaynaklar arasında %30–50 fark olağandır; çubuk aralığı, etiket ise kaynağın niteliğini gösterir.</div>`+
 D.benchmarks.map(g=>{const max=g.scale_max||Math.max(...g.items.map(i=>i.high))*1.1,p=v=>Math.min(100,100*v/max);
  return `<div class="card"><h2>${esc(g.group)}</h2><p class="sub">${esc(g.unit)}${g.threshold?` · <span style="color:var(--bad)">▏</span>${esc(g.threshold.label)}: ${num(g.threshold.value)}`:""}</p>`+
  g.items.map(i=>`<div class="bm"><div><div class="nm">${esc(i.name)}</div><div class="src">${esc(i.source)} · ${esc(i.as_of)}<span class="conf">${esc(CONF[i.confidence]||i.confidence)}</span>${i.note?`<br>${esc(i.note)}`:""}</div></div>
   <div class="track" role="img" aria-label="${esc(i.name)}: ${num(i.low)}–${num(i.high)} ${esc(g.unit)}"><span class="r" style="left:${p(i.low)}%;width:${Math.max(.8,p(i.high)-p(i.low))}%"></span>${g.threshold?`<span class="th" style="left:${p(g.threshold.value)}%"></span>`:""}</div>
   <div class="val">${num(i.low)} – ${num(i.high)}</div></div>`).join("")+`</div>`}).join("");
}

function pageRegs(el){
 const regions=[...new Set(D.regulations.map(r=>r.region))];let rg="";
 el.innerHTML=`<div class="card"><div class="chips" role="group" aria-label="Bölge"><button class="chip on" data-r="">Tümü</button>${regions.map(r=>`<button class="chip" data-r="${esc(r)}">${esc(r)}</button>`).join("")}</div></div><div class="regs" id="rl"></div>`;
 const draw=()=>{$("#rl",el).innerHTML=D.regulations.filter(r=>!rg||r.region===rg).map(r=>`<div class="reg"><span class="st ${esc(r.status)}">${esc(STL[r.status]||r.status)}</span> <span class="tag">${esc(r.region)}</span>
  <h3>${link(r.url,r.name)}</h3><div class="thr">${esc(r.threshold)}</div><div style="color:var(--ink2);font-size:14px">${esc(r.summary)}</div>
  ${(r.milestones||[]).length?`<ul>${r.milestones.map(m=>`<li><b>${dt(m.date)}</b> — ${esc(m.text)}</li>`).join("")}</ul>`:""}
  <div class="src" style="color:var(--muted);font-size:12px;margin-top:10px">Son kontrol: ${esc(r.last_checked)}${r.verify?" · resmî metinden teyit edilmeli":""}</div></div>`).join("")};
 el.querySelectorAll(".chip").forEach(b=>b.onclick=()=>{el.querySelectorAll(".chip").forEach(x=>x.classList.remove("on"));b.classList.add("on");rg=b.dataset.r;draw()});draw();
}

const PAGES=[["Özet",pageOverview],["Haberler",pageNews],["Şirketler",pageCompanies],["Fonlama",pageFunding],["Maliyet ve karbon",pageBench],["Mevzuat",pageRegs]]
 .filter(([n])=>(n!=="Şirketler"||D.companies.length)&&(n!=="Fonlama"||D.rounds.length));
const nav=$("#nav"),main=$("#main");
PAGES.forEach(([name,fn],i)=>{const b=document.createElement("button");b.textContent=name;nav.appendChild(b);
 const sec=document.createElement("section");main.appendChild(sec);let done=false;
 b.onclick=()=>{nav.querySelectorAll("button").forEach(x=>x.classList.remove("on"));main.querySelectorAll("section").forEach(x=>x.classList.remove("on"));
  b.classList.add("on");sec.classList.add("on");if(!done){fn(sec);done=true}window.scrollTo({top:0})};
 if(i===0)b.click()});
"""


def export_standalone_html(profile: str = "team") -> str:
    """
    Tek dosya, sıfır dış bağımlılıklı, katı CSP korumalı bağımsız Atlas Radar HTML çıktısı üretir.
    `profile="public"` kesinlikle yalnızca kamuya açık şirket ve turları içerir (`licensed=True` sızdırmaz).
    """
    view = get_atlas_view(profile=profile)
    clean_companies = []
    for c in view["companies"]:
        cc = {k: v for k, v in c.items() if k not in ("public", "licensed")}
        clean_companies.append(cc)
    clean_rounds = []
    for r in view["rounds"]:
        rr = {k: v for k, v in r.items() if k not in ("public", "licensed")}
        clean_rounds.append(rr)
    payload = {
        "generated_at": view["generated_at"],
        "title": view["title"],
        "subtitle": view["subtitle"],
        "profile": view["profile"],
        "themes": view["themes"],
        "news": view["news"],
        "companies": clean_companies,
        "rounds": clean_rounds,
        "benchmarks": view["benchmarks"],
        "regulations": view["regulations"],
        "publishers": view["publishers"],
    }
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return (
        '<!DOCTYPE html>\n'
        '<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src data:">\n'
        '<meta name="robots" content="noindex,nofollow">\n'
        f'<title>{html.escape(payload["title"])}</title>\n'
        f'<style>\n{_STANDALONE_CSS}\n</style></head><body>\n'
        '<div class="hero"><div class="wrap"><div class="top"><div><h1 id="ttl"></h1><p id="sub"></p></div>\n'
        '<button class="tbtn" id="thm" aria-label="Açık/koyu tema">Açık / koyu</button></div><div class="meta" id="meta"></div></div></div>\n'
        '<nav><div class="wrap" id="nav"></div></nav>\n'
        '<main><div class="wrap" id="main"></div></main>\n'
        '<footer id="foot"></footer>\n'
        f'<script id="data" type="application/json">{json_blob}</script>\n'
        f'<script>{_STANDALONE_JS}</script></body></html>'
    )


def main():
    p = argparse.ArgumentParser(description="Atlas Dekarbonizasyon İstihbarat Aracı")
    p.add_argument("--import-atls", action="store_true", help="atls/*.html dosyalarından data/atlas_data.json oluştur")
    p.add_argument("--refresh", action="store_true", help="Canlı RSS/GNews/OpenAlex kaynaklarını tara")
    p.add_argument("--export", choices=["team", "public"], help="Bağımsız HTML çıktı üret")
    args = p.parse_args()

    if args.import_atls:
        d = import_from_atls_html()
        pub_c = sum(1 for c in d["companies"] if c.get("public"))
        pub_r = sum(1 for r in d["rounds"] if r.get("public"))
        print(f"Atlas aktarımı tamamlandı: {len(d['news'])} haber, {len(d['companies'])} şirket (public={pub_c}), {len(d['rounds'])} tur (public={pub_r}), {len(d['benchmarks'])} maliyet grubu, {len(d['regulations'])} mevzuat.")
    if args.refresh:
        res = refresh_atlas_live()
        print("Canlı tarama:", res)
    if args.export:
        out_dir = KOK / "raporlar"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"atlas_radar_{args.export}.html"
        out_path.write_text(export_standalone_html(args.export), encoding="utf-8")
        print(f"HTML dışa aktarıldı: {out_path}")


if __name__ == "__main__":
    main()
