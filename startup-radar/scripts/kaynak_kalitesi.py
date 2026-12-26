#!/usr/bin/env python3
"""
kaynak_kalitesi.py - Merkezi Haber Yayıncısı, RSS ve Akademik Yayın Kalite Kapısı.

Amaç:
- SEO pazar raporu fabrikalarını, düşük kaliteli PR / içerik çiftliklerini, borsa clickbait
  sitelerini, ABD yerel TV / kasaba gazetelerini ve tüketici EV/yaşam bloglarını elemek.
- Farklı yazılmış aynı yayıncı adlarını kanonik tek biçime dönüştürmek.
- OpenAlex akademik yayınlarını endüstriyel/enerji alaka süzgecinden geçirmek.
- Her haber veya canlı sinyale deterministik `tier` (1 = Uzman / Birincil, 2 = Seçici
  Sektör/Ekonomi Basını, 0 = Engellenen/Gürültü) etiketi atamak.

Sıfır dış bağımlılık (yalnızca Python 3.10+ stdlib).
"""

from __future__ import annotations

import re
import urllib.parse

# ---------------------------------------------------------------- Kanonik Yayıncı Eşleştirmeleri
YAYINCI_KANONIK_HARITA: dict[str, str] = {
    "bloomberg.com": "Bloomberg",
    "chemengonline": "Chemical Engineering Online",
    "chemengonline.com": "Chemical Engineering Online",
    "energy-storage.news": "Energy Storage News",
    "pv magazine global": "pv magazine",
    "pv magazine india": "pv magazine",
    "pv europe": "pv magazine",
    "techcrunch climate": "TechCrunch",
    "techcrunch startups": "TechCrunch",
    "sifted climate tech": "Sifted",
    "sifted europe tech": "Sifted",
    "crunchbase": "Crunchbase News",
    "mercomindia.com": "Mercom Capital Group",
    "esg news.earth": "ESG News",
    "yahoo": "Yahoo Finance",
    "yahoo finance uk": "Yahoo Finance",
    "yahoo! finance canada": "Yahoo Finance",
    "google news": "Google News",
    "https://ascendants.in/": "ascendants.in",
    "https://www.engine.online/": "Engine",
    "https://thepoint.com.au/": "The Point",
    "council, european union": "Council of the European Union",
    "european climate, infrastructure and environment executive agency": "CINEA (EU)",
    "department of energy (.gov)": "U.S. Department of Energy",
    "inspectioneering (ndt & integrity)": "Inspectioneering",
    "dark reading (ics/ot)": "Dark Reading",
    "tech.eu (european deep-tech)": "Tech.eu",
    "robotics & automation news": "Robotics & Automation News",
    "mit news engineering": "MIT News",
    "akademik yayın": "Akademik yayın",
}

# ---------------------------------------------------------------- Tier-1: Uzman Endüstriyel / Deep-Tech / Resmi Kurumlar
TIER_1_YAYINCILAR = {
    # Robotik, NDT, Otomasyon, IIoT, OT Siber
    "inspectioneering", "the robot report", "industrial cyber", "automation world",
    "robotics & automation news", "ieee spectrum", "ieee spectrum robotics",
    "dark reading", "bleepingcomputer", "securityweek", "control global",
    "control engineering", "plant services", "processing magazine", "ndt.net",
    "quality magazine", "hydrocarbon processing", "hydrocarbon engineering",
    "pipeline technology journal", "world pipelines", "chemical engineering online",
    "oil & gas journal", "world oil", "offshore magazine", "rigzone", "iot now",
    "iot analytics", "iot insider", "metrology and quality news", "imaging and machine vision europe",
    "smart industry", "smart water magazine", "power magazine", "power engineering magazine",
    "drivesncontrols.com", "the engineer", "engineer live", "arc advisory",
    "cisco blogs", "dragos", "cloud security alliance (csa)", "cisa",
    "the drone girl", "advanced manufacturing", "manufacturing today",
    "manufacturing digital", "rfid journal", "eenews europe", "design news",
    "mobility engineering technology",
    # Hidrojen, CCUS, SAF, Depolama, Enerji Dönüşümü
    "fuel cells works", "hydrogen central", "hydrogen europe", "hydrogen insight",
    "gasworld", "saf investor", "bioenergy international", "biofuels international magazine",
    "biomass magazine", "energy storage news", "ess news", "carbon brief",
    "carbon herald", "canary media", "latitude media", "pv magazine", "solarpaces",
    "solar builder", "thinkgeoenergy", "renewableenergymagazine.com", "renewables now",
    "utility dive", "esg today", "esg dive", "ctvc sightline climate", "heatmap news",
    "clean air task force", "international council on clean transportation",
    "institute for energy economics and financial analysis (ieefa)",
    "oxford institute for energy studies", "newclimate institute", "ecco think tank",
    "transport & environment", "windeurope", "iata", "energynow.com", "enlit world",
    "refindustry", "world fertilizer", "upstream online", "offshore energy",
    # Deep-Tech / VC / Startup İstihbaratı & Akademik
    "tech.eu", "eu-startups", "tech funding news", "sifted", "crunchbase news",
    "dealroom", "pitchbook", "tracxn", "global venturing", "finsmes", "startupticker.ch",
    "techcrunch", "venturebeat ai", "venturebeat", "siliconangle", "mit news",
    "mit energy initiative", "cornell chronicle", "michigan engineering news",
    "ut austin news", "university of colorado boulder", "nature", "chemistry world",
    "phys.org", "eurekalert!", "iam patent", "mercom capital group", "akademik yayın",
    # Resmi Kamu / Düzenleyici Kurumlar
    "european commission", "council of the european union", "cinea (eu)", "eeas",
    "u.s. department of energy", "australian renewable energy agency (arena)",
    "singapore economic development board (edb)", "greater geneva bern area (ggba)",
    "greater houston partnership", "trellis group", "cleantechnica", "bnamericas",
    "aviation week", "flightglobal", "ship & bunker", "safety4sea",
}

# ---------------------------------------------------------------- Tier-2: Seçici Küresel Ekonomi / Sektör Basını
TIER_2_YAYINCILAR = {
    "reuters", "bloomberg", "financial times", "wsj", "cnbc", "axios",
    "nikkei asia", "south china morning post", "the economist", "the guardian",
    "the economic times", "the globe and mail", "the straits times", "fortune",
    "fast company", "sc media", "security info watch", "cio", "built in",
    "geekwire", "uktn", "betakit", "arcticstartup", "tech in asia", "inc42",
    "36kr", "ked global", "et energyworld", "et manufacturing", "eu-startups",
    "seenews", "s&p global", "fastmarkets", "quantum commodity intelligence",
    "shanghai metals market", "steelorbis", "argus", "icis", "businessgreen",
    "sustainability magazine", "sustainability online", "environment+energy leader",
    "environmental protection online", "e&e news by politico", "anadolu ajansı",
    "dw.com", "bbc", "npr", "arab news", "il sole 24 ore", "la repubblica",
    "biomed", "biodiesel magazine", "ethanol producer magazine", "green fuel journal",
    "bioenergy times", "ends waste & bioenergy", "oils & fats international",
    "european coatings", "natural refrigerants", "industrial info resources",
    "inspenet", "bic magazine", "energytech", "energywatch", "energynews.pro",
    "energy news network", "supply chain dive", "facilities dive", "procurement magazine",
    "engineering news-record", "construction news", "construction briefing",
    "cyber magazine", "ai insider", "iot business news", "iot for all", "all about circuits",
    "linuxgizmos.com", "digitimes", "sdg knowledge hub", "the policy edge",
    "innovationmap", "dallas innovates", "prescouter", "clearblue markets",
    "carboncredits.com", "australian resources & investment", "energetica india magazine",
    "solarquarter", "energies media", "energy digital", "psu watch", "brazil energy insight",
    "mexico business news", "gmk center", "rivieramm.com", "aviation international news",
    "aviation business news", "aerotime", "american journal of transportation",
    "foster", "pei private equity", "jd supra", "akin gump strauss hauer & feld llp",
    "mintz", "mlt aikins", "watson farley & williams", "air liquide", "holcim",
    "iberdrola", "uniper", "technip energies", "bp global", "hitachi global",
    "nrg energy", "techcrunch", "tnglobal", "yourstory.com", "techcabal", "wamda",
    "startup daily", "smartcompany", "businesscloud.co.uk", "the tech buzz",
    "interesting engineering", "calmatters", "canada's national observer", "desmog",
    "anthropocene magazine", "earth.com", "electrek", "escudo digital",
    "trendingtopics.eu", "wowtale", "bwdisrupt", "businessline",
    "business news wales", "business post", "capital brief", "bdaily",
    "open access government", "chosunbiz", "alchempro", "ani news",
    "techafrica news", "tech in africa", "technext.ng", "weetracker", "the africa report",
    "morocco world news", "high north news", "arctic today", "tice news",
    "the times of india", "indiatimes", "macau business", "buenos aires herald",
    "the manila times", "the news international", "premium times nigeria",
}

# ---------------------------------------------------------------- Kesin Engellenecek Çöp / Gürültü Yayıncıları
ENGELLENEN_YAYINCILAR = {
    # SEO pazar raporu fabrikaları
    "indexbox", "openpr.com", "openpr", "fortune business insights",
    "global market insights inc.", "global market insights", "market research future",
    "chemanalyst", "mordor intelligence", "grand view research", "researchandmarkets",
    "precedence research", "verified market research", "cognitivemarketresearch",
    "imarc group", "transparency market research", "data bridge market research",
    # PR bülten / içerik çiftlikleri / AI scraper siteleri
    "globenewswire", "access newswire", "cision news", "ein news", "ein presswire",
    "pr newswire", "prnewswire", "business wire", "businesswire", "webwire", "prweb",
    "citybiz", "omterra.com", "ascendants.in", "https://ascendants.in/",
    "greatreporter", "yespress.io", "journalarta", "megaproject.com", "mvapulse.com",
    "wisevoter", "facebook", "adda247", "ssbcrack", "papnews", "tathya.in",
    "press insider", "karv tech insider", "technology for you", "vision2030.ai",
    "the german view", "the point", "https://thepoint.com.au/", "engine",
    "https://www.engine.online/", "london daily news", "businessupturn",
    "indian startup times", "tekedia", "la brújula verde", "india.com",
    "global advisory experts", "bestmag.co.uk", "www.bestmag.co.uk", "www.aap.com.au",
    "leadersleague.com", "facilitiesmanagement-now.com", "casrai", "substack",
    "the daily brief by zerodha", "resilience media", "scc online", "legal planet",
    "every crs report", "auganix.org", "dd news", "knn india",
    "10/12 industry report", "aeromorning.com", "avi-go", "avitrader aviation news",
    "avweb", "agrolatam", "agweek", "farms.com", "michigan farm news",
    "maven's notebook", "igrow news", "australian museum", "african development bank group",
    "causeartist", "clepa | european association of automotive suppliers",
    "american airlines", "cargo airports & airline services",
    "department of the air force (.mil)", "navy.mil", "omanet.om",
    "arise news", "blueprint newspapers", "spotlight on corruption",
    # Borsa / hisse botları & genel finans toplayıcıları
    "stock titan", "nasdaq", "tradingview", "benzinga", "briefs finance",
    "investing.com", "seeking alpha", "simplywall.st", "simply wall st",
    "zacks investment research", "motley fool", "yahoo", "yahoo finance",
    "yahoo finance uk", "yahoo! finance canada", "msn", "aol",
    # ABD yerel TV çağrı kodları & kasaba gazeteleri
    "fox 10 news", "kbak", "khou", "koin.com", "kptv", "ktsm 9 news",
    "wbrz", "wemu", "wgno", "wlwt", "wmbf", "wlrfm.com",
    "baton rouge business report", "black hills pioneer", "inforum",
    "leesburg daily commercial", "new orleans citybusiness", "oak ridger",
    "seacoastonline.com", "solomon's words for the wise", "the wellsville sun",
    "statesman journal", "sun herald", "syracuse.com", "texarkana today",
    "the victoria advocate", "the san joaquin valley sun", "north dakota monitor",
    "the business journals", "latin times", "nation.cymru", "the new lede",
    "the lens", "steel and stainless steel news", "yieh corp.",
    # Tüketici EV / oto / mikromobilite blogları
    "gm authority", "the buzz - electric vehicle news", "zag daily", "evertiq",
    "gasgoo", "fuel oil news",
    # Alakasız yabancı dil / scraper başlıklar
    "українські національні новини (унн)", "أراجيك - arageek",
    "وكالة الأنباء العمانية (العمانية)", "뉴스1", "매일경제",
}

ENGELLENEN_DOMAIN_KALIPLARI = (
    "indexbox.io", "openpr.com", "fortunebusinessinsights.com", "gminsights.com",
    "marketresearchfuture.com", "chemanalyst.com", "mordorintelligence.com",
    "grandviewresearch.com", "researchandmarkets.com", "precedenceresearch.com",
    "verifiedmarketresearch.com", "einpresswire.com", "einnews.com", "accessnewswire.com",
    "prnewswire.com", "globenewswire.com", "businesswire.com", "webwire.com", "prweb.com",
    "simplywall.st", "stocktitan.net", "zacks.com", "benzinga.com", "seekingalpha.com",
    "investing.com", "tradingview.com", "yahoo.com", "msn.com", "facebook.com",
    "instagram.com", "tiktok.com", "pinterest.com", "reddit.com", "quora.com",
    "adda247.com", "ssbcrack.com", "wisevoter.com", "yespress.io", "greatreporter.com",
    "ascendants.in", "omterra.com", "journalarta.com", "papnews.com", "tathya.in",
    "thepoint.com.au", "gmauthority.com",
)

# ABD yerel TV istasyon çağrı kodları (WLWT, KPTV, KOIN, KHOU vb.)
_LOCAL_TV_RE = re.compile(r"^[kw][a-z]{3}(?:\.com|\s+news|\s+\d|\b)", re.IGNORECASE)

# SEO rapor fabrikası, hisse botu, alakasız yerel olay ve Nigeria P&ID dava gürültüsü
GURULTU_BASLIK_RE = re.compile(
    r"(\bmarket\s+(?:size|share|forecast|outlook|growth|analysis|report|worth|valuation)\b|"
    r"\bcagr\b.{0,40}\b(?:forecast|202\d|203\d)\b|"
    r"\b(?:forecast|projected)\s+(?:to|through|by|period)\s+203\d\b|"
    r"\bstock\s+(?:price|surge|plunge|rating|dividend|target)\b|"
    r"\bshares\s+(?:bought|sold|acquired|trimmed)\b|"
    r"\bearnings\s+call\s+transcript\b|"
    r"\bobituary\b|\bstormwater.{0,25}grease\b|\bdrain\s+grease\b|"
    r"\bammonia\s+leak\s+at.{0,40}(?:cold\s+storage|ice\s+cream|citrus|dairy|poultry|meat)\b|"
    r"\b(?:nigeria|arbitration|high\s+court|corruption|vulture).{0,45}p&id\b|"
    r"\bp&id\b.{0,45}(?:nigeria|arbitration|court|judgment|scandal|fraud)\b|"
    r"\bcolosseum\b|\bpharaoh\b|\bsarcophagus\b|\bcooking\s+stove\b|"
    r"\belectric\s+(?:car|suv|sedan|scooter|bike)\b|\btesla\s+model\b|\bbyd\s+dolphin\b|"
    r"\brooftop\s+solar\s+rebate\b|\biphone\b|\bsmartphone\b)",
    re.IGNORECASE,
)

# Crunchbase şirket dizin sayfası stub'larını (gerçek haber olmayan "<Firma> - Crunchbase") ele
_CRUNCHBASE_STUB_RE = re.compile(r"\s*[-–|]\s*crunchbase(?:\s+company\s+profile|\s+funding)?\s*$", re.IGNORECASE)

# OpenAlex akademik yayınlar için endüstriyel/enerji alaka kontrolü ve gürültü filtresi
_AKADEMIK_ALLOW_RE = re.compile(
    r"\b(electroly[sz]er|electroly[sz]ers|electrolysis|pem\b|aem\b|soec\b|hydrogen|ammonia|"
    r"saf\b|sustainable\s+aviation\s+fuel|e-?fuel|hydrocrack|desulfuriz|refiner(?:y|ies)|"
    r"petrochemical|carbon\s+capture|ccus|direct\s+air\s+capture|thermal\s+energy\s+storage|"
    r"heat\s+pump|heat\s+battery|molten\s+salt|waste\s+heat|industrial\s+ai|predictive\s+maintenance|"
    r"fault\s+diagnosis|electrical\s+signature|digital\s+twin|point\s+cloud|lidar|p&id|"
    r"scada|ics\s+security|ot\s+security|cybersecurity|iec\s*62443|data\s+diode|"
    r"ndt\b|non-?destructive|ultrasonic|eddy\s+current|emat\b|guided\s+wave|pipeline\s+inspection|"
    r"corrosion|cui\b|iiot|wirelesshart|lorawan|atex|iecex|autonomous\s+inspection|"
    r"inspection\s+robot|quadruped|uav\b|drone|optical\s+gas\s+imaging|methane\s+leak|"
    r"membrane\s+separation|zero\s+liquid\s+discharge|wastewater\s+treatment|desalination|"
    r"photovoltaic|solar\s+pv|thermograph|heat\s+exchanger|fired\s+heater|steam\s+trap)\b",
    re.IGNORECASE,
)

_AKADEMIK_BLOCK_RE = re.compile(
    r"\b(probiotic|saccharomyces|nutraceutical|wound|obesity|neurodegenerat|ciprofloxacin|"
    r"potato|soybean|camel\s+grazing|rodent|microbiota|manure|sugar\s+beet|crop\s+disease|"
    r"invasive\s+species|mangrove|clinical\s+trial|cancer|tumor|alzheimer|diabetes|patient|"
    r"hospital|surgery|vaccine|pedagog|feminis|post-?labor|yemeni\s+banks|dutch\s+disease|"
    r"diplomacy|hormuz|spacetime|semantic\s+sovereignty|gaia\s+shield|fragile\s+civilization|"
    r"catering\s+logistics|smart\s+cit(?:y|ies)|owner-?occupied|residential\s+retrofit|"
    r"satellite\s+pollution|colosseum|archaeolog|sarcophagus)\b",
    re.IGNORECASE,
)

_NON_LATIN_HEAVY_RE = re.compile(r"[\u0400-\u04FF\u0600-\u06FF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")


def _domain_al(url: str) -> str:
    if not url:
        return ""
    u = url if "://" in url else "https://" + url
    try:
        host = urllib.parse.urlparse(u).netloc.lower()
    except Exception:
        return ""
    return host[4:] if host.startswith("www.") else host


def yayinci_normallestir(yayinci: str, url: str = "") -> str:
    """Yayıncı adını kanonik biçime getirir; bozuk URL etiketlerini temizler."""
    ham = (yayinci or "").strip()
    if ham.startswith(("http://", "https://")):
        dom = _domain_al(ham)
        if dom:
            ham = dom
    anahtar = re.sub(r"\s+", " ", ham).strip().lower()
    if anahtar in YAYINCI_KANONIK_HARITA:
        return YAYINCI_KANONIK_HARITA[anahtar]
    if ham.lower() in YAYINCI_KANONIK_HARITA:
        return YAYINCI_KANONIK_HARITA[ham.lower()]
    if not ham and url:
        return _domain_al(url)
    return ham


def akademik_yayin_uygun_mu(baslik: str) -> bool:
    """OpenAlex akademik yayınlarının endüstriyel/enerji odağına uygun olup olmadığını denetler."""
    t = (baslik or "").strip()
    if len(t) < 25:
        return False
    if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}", t):
        return False
    if _NON_LATIN_HEAVY_RE.search(t):
        return False
    if _AKADEMIK_BLOCK_RE.search(t):
        return False
    if "_" in t and " " not in t:
        return False
    return bool(_AKADEMIK_ALLOW_RE.search(t))


def haber_kaynagi_degerlendir(
    yayinci: str,
    url: str = "",
    baslik: str = "",
    strict_allowlist: bool = False,
) -> dict:
    """
    Bir haber kaynağını ve başlığını 3 katmanlı güven kapısından geçirir:
    - tier 1: Uzman endüstriyel / deep-tech / resmi kurum
    - tier 2: Seçici güvenilir ekonomi / sektör basını
    - tier 0: Engellenen / gürültülü / doğrulanmamış kaynak
    """
    kanonik = yayinci_normallestir(yayinci, url)
    k_low = kanonik.lower().strip()
    ham_low = (yayinci or "").lower().strip()
    dom = _domain_al(url)
    baslik_s = (baslik or "").strip()

    # 1. Boş veya alakasız alfabe / Crunchbase stub / SEO gürültü başlığı kontrolü
    if not kanonik:
        return {"gecerli": False, "yayinci": "", "tier": 0, "etiket": "Engellendi", "neden": "Boş yayıncı"}
    if _NON_LATIN_HEAVY_RE.search(kanonik):
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "Hedef dışı alfabe/bölge yayını"}
    if _CRUNCHBASE_STUB_RE.search(baslik_s):
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "Dizin profil stub'ı"}
    if baslik_s and GURULTU_BASLIK_RE.search(baslik_s):
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "SEO / gürültü başlık kalıbı"}

    # 2. Açık kara liste (domain, ad ve yerel TV çağrı kodu)
    if ham_low in ENGELLENEN_YAYINCILAR or k_low in ENGELLENEN_YAYINCILAR:
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "Kara liste yayıncı"}
    if dom and any(dom == d or dom.endswith("." + d) for d in ENGELLENEN_DOMAIN_KALIPLARI):
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "Kara liste domain"}
    if _LOCAL_TV_RE.match(kanonik) and k_low not in TIER_1_YAYINCILAR and k_low not in TIER_2_YAYINCILAR:
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Engellendi", "neden": "Yerel TV çağrı kodu"}

    # 3. Akademik yayın özel kontrolü
    if k_low == "akademik yayın" or dom in ("doi.org", "openalex.org"):
        if baslik_s and not akademik_yayin_uygun_mu(baslik_s):
            return {"gecerli": False, "yayinci": "Akademik yayın", "tier": 0, "etiket": "Engellendi", "neden": "Endüstriyel odak dışı akademik yayın"}
        return {"gecerli": True, "yayinci": "Akademik yayın", "tier": 1, "etiket": "Akademik Spin-Off", "neden": "Doğrulanmış Ar-Ge / akademik"}

    # 4. Tier-1 ve Tier-2 allowlist kontrolü
    if k_low in TIER_1_YAYINCILAR or (dom.endswith((".gov", ".europa.eu", ".edu"))):
        return {"gecerli": True, "yayinci": kanonik, "tier": 1, "etiket": "Tier-1 Uzman Yayın", "neden": "Onaylı Tier-1 kaynak"}
    if k_low in TIER_2_YAYINCILAR:
        return {"gecerli": True, "yayinci": kanonik, "tier": 2, "etiket": "Tier-2 Sektör Basını", "neden": "Onaylı Tier-2 kaynak"}

    # 5. Google News / Bing News gibi açık sorgularda bilinmeyen siteleri sıkı süz
    if strict_allowlist:
        return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Filtrelendi", "neden": "Allowlist dışı açık web kaynağı"}

    # Arşiv temizliğinde yalnızca tanınmış/güvenilir yayınları geçir
    return {"gecerli": False, "yayinci": kanonik, "tier": 0, "etiket": "Doğrulanmadı", "neden": "Güvenilir yayıncı listesinde yok"}
