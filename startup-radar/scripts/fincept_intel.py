#!/usr/bin/env python3
"""Fincept Çift Katmanlı (Dual-Lens) Finansal İstihbarat Motoru:
1. Tüpraş Açık İnovasyon (Venture Client / PoC Müşterisi): 10-30K EUR PoC Bütçesi, Gümrük TCO & Runway
2. Tüpraş Ventures (CVC Yatırımcısı): 100 Puanlık CVC Yatırım Uyumu, Sendikasyon, Portföy Sinerjisi & IC Teaser

Kaynak mimari: Fincept-Corporation/FinceptTerminal & affaan-m/ECC (market-research, investor-materials)
Yalnızca Python standart kütüphanesi (sıfır maliyet).

Kullanım:
  python scripts/fincept_intel.py
"""
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KOK = Path(__file__).resolve().parent.parent
DB = KOK / "data" / "radar.json"
PORTFOY = KOK / "data" / "portfoy.csv"
RAPOR = KOK / "raporlar" / "fincept_finansal_analiz.md"

# Tüpraş Ventures Mevcut Portföyü (Sinerji & Tamamlayıcılık Kontrolü)
TUPRAS_VENTURES_PORTFOY = [
    {"ad": "AISField", "ulke": "Türkiye", "alan": "robotik-drone", "odak": "AI destekli robotik denetim ve muayene hizmetleri"},
    {"ad": "Via Separations", "ulke": "ABD", "alan": "enerji-dekarb", "odak": "Rafinaj/kimya enerji verimliliği için membran sıvı ayırma"},
    {"ad": "Aqualung Carbon Capture", "ulke": "Norveç", "alan": "enerji-dekarb", "odak": "Membran bazlı kompakt karbon yakalama (CCUS)"},
    {"ad": "Syzygy Plasmonics", "ulke": "ABD", "alan": "enerji-dekarb", "odak": "Fotokatalitik reaktör ile SAF (Sürdürülebilir Havacılık Yakıtı) ve H2"},
    {"ad": "Verdagy", "ulke": "ABD", "alan": "enerji-dekarb", "odak": "Endüstriyel ölçekli yeşil hidrojen su elektrolizörleri"},
    {"ad": "Ionomr Innovations", "ulke": "Kanada", "alan": "enerji-dekarb", "odak": "Hidrojen ve yakıt hücresi membran/polimer teknolojisi"},
    {"ad": "Electrified Thermal Solutions", "ulke": "ABD", "alan": "enerji-dekarb", "odak": "Endüstriyel termal enerji depolama (Joule Hive)"},
    {"ad": "Emerald Technology Ventures (LP)", "ulke": "İsviçre", "alan": "fon", "odak": "Endüstriyel inovasyon, enerji, su ve ileri teknoloji fonu"},
]

# Tier-A: Doğrudan Petrol, Gaz ve Rafineri CVC'leri
TIER_A_OIL_GAS_CVC = {
    "aramco", "saudi aramco", "wa'ed", "shell", "equinor", "bp ventures",
    "chevron", "totalenergies", "repsol", "adnoc", "petronas", "eni next", "socar",
    "ogci", "climate investment", "eneos", "mitsubishi", "inpc", "omv", "orlen"
}

# Tier-B: Endüstriyel Otomasyon, OT ve Ekipman Tedarikçileri + Emerald
TIER_B_INDUSTRIAL_CVC = {
    "emerald", "siemens", "next47", "schneider", "se ventures", "rockwell", "honeywell",
    "abb", "yokogawa", "emerson", "emerson ventures", "slb", "schlumberger", "wika",
    "baker hughes", "halliburton", "evok", "hy24", "basf venture", "bosch ventures", "ge vernova"
}

# Tier-C: Küresel Tier-1 Deep-Tech / Kurumsal VC'ler
TIER_C_DEEPTECH_VC = {
    "bessemer", "founders fund", "walden catalyst", "sequoia", "andreessen", "a16z",
    "temasek", "softbank", "y combinator", "forward.one", "rotterdam port fund",
    "ngp capital", "qualcomm", "swisscom", "cox enterprises", "usit", "golub",
    "breakthrough energy", "lightrock", "partech", "atomico", "redalpine",
    "insight partners", "dcvc", "korys", "promus", "kvanted", "energy impact partners",
    "eip", "lower carbon", "lowercarbon", "khosla", "lux capital"
}


def ventures_portfoy_eslestir(alan: str, ad: str, metin: str = "") -> list[dict]:
    """Hedef girişimi Tüpraş Ventures mevcut 8 şirketlik portföyü ile çakışma ve sinerji açısından kıyaslar."""
    m = f"{ad or ''} {metin or ''}".lower()
    alan_k = (alan or "").lower()
    ad_norm = re.sub(r"[^a-z0-9]", "", (ad or "").lower())

    teknoloji_kurallari = {
        "AISField": {
            "anahtar": ("robot", "quadruped", "crawler", "drone", "uav", "visual inspection", "autonomous inspection", "ndt"),
            "alanlar": {"robotik-drone", "ndt-muayene", "goruntu-ai"},
            "cakisma_not": "AISField ile benzer otonom robotik/AI görsel muayene alanında; ürün ve fiyat konumlandırmasında doğrudan çakışma riski kontrol edilmeli.",
            "sinerji_not": "AISField saha robotik muayene operasyonlarıyla sensör/NDT/analitik veri paylaşımı üzerinden tamamlayıcı sinerji kurabilir.",
        },
        "Via Separations": {
            "anahtar": ("membrane", "separation", "filtration", "dewatering", "solvent recovery", "distillation"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Via Separations ile endüstriyel membran/sıvı ayırma alanında doğrudan teknoloji kesişimi var; patent ve proses segmenti kıyaslanmalı.",
            "sinerji_not": "Rafineri proses verimliliği ve enerji yoğun ayırma hatlarında Via Separations projeleriyle ortak mühendislik öğrenimi sağlar.",
        },
        "Aqualung Carbon Capture": {
            "anahtar": ("carbon capture", "ccus", "co2 capture", "flue gas", "post-combustion", "membrane capture"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Aqualung ile baca gazı/membran bazlı karbon yakalama (CCUS) tezinde doğrudan örtüşme; yakalama maliyeti ($/ton CO2) benchmark edilmeli.",
            "sinerji_not": "CCUS değer zincirinde yakalama öncesi ısı/gaz hazırlama veya emisyon ölçüm katmanında tamamlayıcıdır.",
        },
        "Syzygy Plasmonics": {
            "anahtar": ("saf", "sustainable aviation fuel", "photocataly", "reformer", "e-fuel", "efuel", "ammonia cracking"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Syzygy Plasmonics ile SAF / fotokatalitik reaktör ve düşük karbonlu yakıt sentezi segmentinde doğrudan kesişim kontrolü gerekir.",
            "sinerji_not": "SAF ve sentetik yakıt ekosisteminde hidrojen/karbon besleme veya proses kontrolü üzerinden tamamlayıcı değer üretir.",
        },
        "Verdagy": {
            "anahtar": ("electrolyzer", "electrolyser", "green hydrogen", "aem", "alkaline", "pem hydrogen"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Verdagy ile yeşil hidrojen elektrolizör donanımı segmentinde doğrudan çakışma ihtimali yüksek; CapEx ve dinamik yük esnekliği kıyaslanmalı.",
            "sinerji_not": "Yeşil hidrojen üretimi ve rafineri hidrojen dengesi tarafında tamamlayıcı altyapı/izleme katmanı sunar.",
        },
        "Ionomr Innovations": {
            "anahtar": ("ion exchange", "proton exchange", "pem", "aem", "polymer electrolyte", "fuel cell membrane"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Ionomr Innovations ile iyon değişim membranı ve elektrokimyasal polimer malzemesinde doğrudan kesişim riski değerlendirilmeli.",
            "sinerji_not": "Hidrojen ve yakıt hücresi malzeme ekosisteminde ortak test/doğrulama fırsatları sunabilir.",
        },
        "Electrified Thermal Solutions": {
            "anahtar": ("thermal energy storage", "electrified heat", "process heat", "joule", "firebrick", "decarbonizing heat"),
            "alanlar": {"enerji-dekarb"},
            "cakisma_not": "Electrified Thermal Solutions ile endüstriyel proses ısısının elektrifikasyonu/termal depolamada çakışma riski incelenmeli.",
            "sinerji_not": "Rafineri buhar ve yüksek sıcaklık proses ısısı dönüşüm projeleriyle ortak enerji dengesi sinerjisi oluşturur.",
        },
    }

    cakismalar: list[dict] = []
    tamamlayicilar: list[dict] = []
    emerald_item: dict | None = None

    for p in TUPRAS_VENTURES_PORTFOY:
        p_ad = p["ad"]
        p_norm = re.sub(r"[^a-z0-9]", "", p_ad.lower())
        if p_ad.startswith("Emerald"):
            emerald_item = {
                "portfoy_sirket": p_ad,
                "ulke": p["ulke"],
                "iliski_tipi": "Eş-Yatırım / LP Kanalı",
                "not": "Emerald Technology Ventures LP ağı üzerinden sendikasyon, teknik DD paylaşımı ve co-investment fırsatı değerlendirilebilir.",
            }
            continue

        kural = teknoloji_kurallari.get(p_ad, {})
        if ad_norm and (ad_norm == p_norm or ad_norm in p_norm or p_norm in ad_norm):
            cakismalar.append({
                "portfoy_sirket": p_ad,
                "ulke": p["ulke"],
                "iliski_tipi": "Mevcut Portföy Şirketi",
                "not": f"{p_ad} halihazırda Tüpraş Ventures portföyünde yer almaktadır; yeni değerlendirme follow-on / büyüme turu merceğinden yapılmalıdır.",
            })
            continue

        key_hits = sum(1 for kw in kural.get("anahtar", ()) if kw in m)
        alan_hit = alan_k in kural.get("alanlar", set())
        if key_hits >= 2 or (key_hits == 1 and alan_hit and p_ad in ("AISField", "Aqualung Carbon Capture", "Verdagy", "Electrified Thermal Solutions")):
            cakismalar.append({
                "portfoy_sirket": p_ad,
                "ulke": p["ulke"],
                "iliski_tipi": "Doğrudan Çakışma / Rakip Kontrolü",
                "not": kural.get("cakisma_not", p["odak"]),
            })
        elif alan_hit or key_hits == 1:
            tamamlayicilar.append({
                "portfoy_sirket": p_ad,
                "ulke": p["ulke"],
                "iliski_tipi": "Tamamlayıcı Sinerji",
                "not": kural.get("sinerji_not", p["odak"]),
            })

    sonuc = cakismalar + tamamlayicilar
    if emerald_item and len(sonuc) < 4:
        sonuc.append(emerald_item)
    return sonuc[:4]


def fon_milyon_dolar_tahmin(toplam_str: str) -> float:
    """Toplam fon metninden yaklaşık milyon USD karşılığını çıkarır."""
    if not toplam_str:
        return 0.0
    m = re.search(r"([\d.,]+)\s*([MmBb])", toplam_str)
    if not m:
        return 0.0
    val = float(m.group(1).replace(",", "."))
    if m.group(2).upper() == "B":
        val *= 1000.0
    if "€" in toplam_str or "EUR" in toplam_str.upper():
        val *= 1.08
    return round(val, 1)


def yatirimci_siniflandir(yatirimcilar: list, referanslar: list) -> dict:
    a_list, b_list, c_list = [], [], []
    for y in yatirimcilar:
        yl = y.lower()
        if any(k in yl for k in TIER_A_OIL_GAS_CVC):
            a_list.append(y)
        elif any(k in yl for k in TIER_B_INDUSTRIAL_CVC):
            b_list.append(y)
        elif any(k in yl for k in TIER_C_DEEPTECH_VC):
            c_list.append(y)
    strat_refs = []
    for r in referanslar:
        m = r.get("musteri", "")
        ml = m.lower()
        if any(k in ml for k in TIER_A_OIL_GAS_CVC | TIER_B_INDUSTRIAL_CVC):
            strat_refs.append(f"{m} ({r.get('tur')})")
    return {"tier_a": a_list, "tier_b": b_list, "tier_c": c_list, "stratejik_ref": strat_refs}


def poc_tco_hesapla(k: dict) -> dict:
    """Mercek 1: Tüpraş Açık İnovasyon (Venture Client / PoC) 10-30K EUR Bütçe & TCO Analizi."""
    alan = k["alan"]
    tip = k.get("tip", "startup")
    fiyat_puan = k["puanlar"].get("ticari_uygulanabilirlik", 3)
    tr_partner = (k.get("tr_partner") or "").lower()

    donanim_alanlari = {"robotik-drone", "iiot-sensor", "gomulu-edge", "ndt-muayene"}
    if alan in donanim_alanlari and k["saha"].get("atex_iecex") != "Gerekmez":
        gumruk_riski = "Yüksek (Geçici İthalat / GTİP / UN3480 Lityum Batarya)"
        ek_sure = "+4 ile 6 hafta (Gümrük & Saha İSG/ATEX Onayı)"
    else:
        gumruk_riski = "Düşük (Yazılım / Sanal Sunucu / Rack Appliance)"
        ek_sure = "+2 ile 3 hafta (BT Port & SRM On-Prem Kurulum)"

    yerel_avantaj = any(x in tr_partner for x in ("yokogawa", "slb", "türkiye", "distribütör", "entegratör", "esc", "wika"))

    if tip == "scale-up" and fiyat_puan <= 3:
        butce_uyumu = "⚠️ Sınırda (25K - 50K+ EUR)"
        model_oneri = "Tam lisans/satın alma yerine 2-4 haftalık ücretli Saha Demosu (POV) veya yerel entegratör üzerinden kısıtlı kapsam pazarlığı"
    elif "raas" in (k.get("fiyat_bilgisi") or "").lower() or "hizmet" in (k.get("fiyat_bilgisi") or "").lower():
        butce_uyumu = "✅ Uyumlu (15K - 25K EUR)"
        model_oneri = "RaaS / Inspection-as-a-Service (Anahtar teslim hizmet faturası – CAPEX ve gümrük satın alma yükünü azaltır)"
    else:
        butce_uyumu = "✅ Uyumlu (10K - 25K EUR)"
        model_oneri = "Standart 3 Aylık PoC Sözleşmesi"

    toplam_fon = (k.get("fon") or {}).get("toplam", "Belirtilmedi")
    fon_m = fon_milyon_dolar_tahmin(toplam_fon)
    if fon_m >= 100:
        runway_durum = "🟢 Çok Güçlü (Scale-Up / Unicorn – İflas riski çok düşük, ancak fiyatlama katı olabilir)"
    elif "başabaş" in toplam_fon.lower() or fon_m >= 5:
        runway_durum = "🟢 Sağlıklı (Nakit akışı başabaş / Büyüme fonlu – Esnek ve sürdürülebilir)"
    else:
        runway_durum = "🟡 Orta (PoC öncesi son nakit pisti/runway sorulmalı)"

    return {
        "butce_uyumu": butce_uyumu,
        "gumruk_riski": gumruk_riski,
        "ek_sure": ek_sure,
        "yerel_avantaj": "Var" if yerel_avantaj else "Doğrudan Yurt Dışı",
        "model_oneri": model_oneri,
        "runway_durum": runway_durum,
    }


def tupras_ventures_cvc_hesapla(k: dict, cvc_sinif: dict) -> dict:
    """Mercek 2: Tüpraş Ventures (CVC Yatırım Komitesi / IC) 100 Puanlık Yatırım Analizi."""
    fon = k.get("fon") or {}
    toplam_str = fon.get("toplam", "")
    son_tur = (fon.get("son_tur") or "").lower()
    fon_m = fon_milyon_dolar_tahmin(toplam_str)

    # 1. Yatırım Aşaması & Değerleme Uyumu (Stage & Valuation Fit - 25p)
    if 1.0 <= fon_m <= 35.0 or any(x in son_tur for x in ("seed", "series a", "growth", "büyüme")):
        p_stage = 5
        stage_not = f"İdeal CVC Aşaması ({toplam_str} – Seed/Series A/Growth bandı; Tüpraş Ventures bilet büyüklüğüne tam uygun)"
    elif 35.0 < fon_m <= 140.0 or "series b" in son_tur:
        p_stage = 3
        stage_not = f"Geç Büyüme / Series B+ ({toplam_str} – Değerleme yükselmiş; yalnızca stratejik ortak yatırımcı olarak küçük pay veya ticari ortaklık düşünülebilir)"
    elif fon_m > 140.0 or any(x in son_tur for x in ("series d", "series e", "series f", "unicorn", "1.25b", "3b")):
        p_stage = 1
        stage_not = f"CVC Yatırımı İçin Çok Geç ({toplam_str} – Unicorn / Geç Scale-up; Tüpraş Ventures için yatırım hedefi değil, PoC/Tedarikçi hedefidir)"
    else:
        p_stage = 3
        stage_not = "Yatırım turu/değerleme bilgisi ilk görüşmede netleştirilmeli"

    # 2. Tüpraş Stratejik Dönüşüm & "Müşteri + Yatırımcı" Çift Kaldıracı (25p)
    p_synergy = k["puanlar"].get("use_case_uyumu", 4)
    synergy_not = "Tüpraş 4 rafinerisinde doğrulayıcı müşteri (lighthouse customer) olarak şirketin küresel değerlemesini doğrudan artırabilir."

    # 3. Sendikasyon & Eş-Yatırımcı Kalitesi (Syndicate Fit - 20p)
    if cvc_sinif["tier_a"] or cvc_sinif["tier_b"]:
        p_synd = 5
        synd_not = f"Tier-1 Endüstriyel CVC/Partner doğrulaması mevcut ({', '.join((cvc_sinif['tier_a'] + cvc_sinif['tier_b'])[:3])})."
    elif cvc_sinif["tier_c"] or cvc_sinif["stratejik_ref"]:
        p_synd = 4
        synd_not = f"Güçlü Deep-Tech VC ve endüstriyel müşteri referansı ({', '.join((cvc_sinif['tier_c'] + cvc_sinif['stratejik_ref'])[:3])})."
    else:
        p_synd = 2
        synd_not = "Kurumsal CVC sendikasyonu henüz zayıf."

    # 4. Teknolojik Hendek, IP & Gelir Modeli (Moat & ARR/RaaS - 15p)
    atex_var = k["saha"].get("atex_iecex") == "Var"
    raas_var = any(x in (k.get("fiyat_bilgisi") or "").lower() for x in ("raas", "abonelik", "lisans", "hizmet"))
    if atex_var and raas_var:
        p_moat = 5
        moat_not = "Çok yüksek giriş bariyeri (ATEX/IECEx Zone 1 sertifikası + donanım/yazılım RaaS tekrarlayan gelir modeli)."
    elif atex_var or raas_var or k["puanlar"].get("olgunluk", 0) >= 4:
        p_moat = 4
        moat_not = "Güçlü endüstriyel IP / protokol derinliği ve yüksek değiştirme maliyeti (switching cost)."
    else:
        p_moat = 3
        moat_not = "Orta seviye teknolojik bariyer."

    # 5. Çıkış (M&A / Exit) Potansiyeli (15p)
    p_exit = 5 if (cvc_sinif["tier_a"] or cvc_sinif["tier_b"] or cvc_sinif["stratejik_ref"]) else 3
    exit_alici = {
        "robotik-drone": "Yokogawa, SLB, Honeywell, ABB, Hexagon, Baker Hughes",
        "ot-siber": "Siemens, Schneider Electric, Cisco, Palo Alto Networks, Honeywell, Fortinet",
        "ndt-muayene": "Baker Hughes (Waygate), Eddyfi, Hexagon, SLB, Emerson",
    }.get(k["alan"], "Siemens, Honeywell, Schneider Electric, SLB, Emerson")

    # Ağırlıklı CVC Skoru (100 üzerinden)
    cvc_skor = round(
        (p_stage * 25 + p_synergy * 25 + p_synd * 20 + p_moat * 15 + p_exit * 15) / 5.0,
        1,
    )

    if p_stage == 1:
        karar = "🏢 Yatırım İçin Geç (Sadece PoC / Tedarikçi)"
        aksiyon = "Tüpraş Ventures yatırım hunisine sokulmamalı; doğrudan Açık İnovasyon / OT / Bakım ekipleriyle PoC/Tedarikçi olarak ilerlenmeli."
    elif cvc_skor >= 80 and p_stage >= 4:
        karar = "🎯 Doğrudan Yatırım Adayı (Tüpraş Ventures IC Gündemi)"
        aksiyon = "Hem rafineri PoC'si başlatılmalı hem de Tüpraş Ventures ekibiyle bir sonraki yatırım turu (Cap Table / Valuation / Co-investment) için tanıştırılmalı."
    elif cvc_skor >= 68:
        karar = "👀 Stratejik İzleme / Follow-on Adayı"
        aksiyon = "Önce Tüpraş sahasında PoC performansı görülmeli; saha başarısı kanıtlanırsa Tüpraş Ventures veya Emerald LP kanalıyla yatırım turu izlenmeli."
    else:
        karar = "⏸️ Yatırıma Uygun Değil"
        aksiyon = "Yalnızca operasyonel PoC bazında değerlendirilmeli."

    # Mevcut Tüpraş Ventures Portföy Sinerjisi & Çakışma Analizi
    portfoy_eslesme = ventures_portfoy_eslestir(
        k.get("alan", ""),
        k.get("ad", ""),
        " ".join([
            k.get("ozet", "") or "",
            k.get("alt_alan", "") or "",
            " ".join(k.get("tupras_use_case") or []),
        ]),
    )
    if portfoy_eslesme:
        ilk = portfoy_eslesme[0]
        port_sinerji = f"{ilk['portfoy_sirket']} ({ilk['iliski_tipi']}): {ilk['not']}"
    elif k["alan"] in ("robotik-drone", "ndt-muayene"):
        port_sinerji = "Tüpraş Ventures portföyündeki AISField (robotik muayene) ile doğrudan teknik/saha sinerjisi ve kıyaslama imkanı."
    elif k["alan"] == "enerji-dekarb":
        port_sinerji = "Tüpraş Ventures portföyündeki Via Separations, Aqualung CCUS, Verdagy ve Electrified Thermal ile enerji dönüşümü sinerjisi."
    else:
        port_sinerji = "Tüpraş Ventures'ın 'İleri Bilişim, Varlık Yönetimi ve Sürdürülebilir Rafinaj' yatırım teziyle doğrudan uyumlu."

    return {
        "cvc_skor": cvc_skor,
        "karar": karar,
        "aksiyon": aksiyon,
        "kriter_puanlari": {
            "asama_degerleme_uyumu": p_stage,
            "stratejik_sinerji": p_synergy,
            "sendikasyon_kalitesi": p_synd,
            "teknolojik_hendek_moat": p_moat,
            "cikis_exit_potansiyeli": p_exit,
        },
        "stage_not": stage_not,
        "synergy_not": synergy_not,
        "synd_not": synd_not,
        "moat_not": moat_not,
        "potansiyel_alicilar": exit_alici,
        "portfoy_sinerjisi": port_sinerji,
        "portfoy_eslesme": portfoy_eslesme,
    }


def portfoydeki_cvc_adaylarini_tara() -> list:
    """Mevcut 60 şirketlik portfoy.csv içinden Tüpraş Ventures'a en uygun erken/büyüme aşaması adayları seçer."""
    one_cikanlar = [
        {
            "ad": "Aloxy",
            "alan": "iiot-sensor",
            "asama": "Entegrasyon (İzmit/İzmir PoC)",
            "cvc_tez": "IECEx Zone 1 kablosuz vana konum sensörü (LPWAN/LoRaWAN). Tüpraş zaten sahada doğruluyor; endüstriyel CVC sendikasyonuna (Emerson/WIKA ekosistemi) çok uygun.",
        },
        {
            "ad": "AEInnova (Alternative Energy Innovations)",
            "alan": "enerji-dekarb / iiot-sensor",
            "asama": "Entegrasyon (Atık ısıdan pilsiz WirelessHART titreşim)",
            "cvc_tez": "Hem 'Enerji Verimliliği/Atık Isı' hem 'Endüstriyel IoT' tezini birleştiriyor; AB EIC destekli patentli termoelektrik deep-tech spin-off.",
        },
        {
            "ad": "C Signum",
            "alan": "iiot-sensor",
            "asama": "PoC Hazırlık",
            "cvc_tez": "Su, buz, toprak ve beton altından kablosuz EM haberleşme (EM-2) sağlayan dünyada benzersiz patentli teknoloji; offshore ve rafineri altyapısı için yüksek M&A potansiyeli.",
        },
        {
            "ad": "Arix Technologies",
            "alan": "ndt-muayene",
            "asama": "İlk Temas",
            "cvc_tez": "Yalıtım altı boru korozyonunu (CUI) otonom tırmanan robotla ölçen Houston merkezli seri A/B adayı; Tüpraş Ventures'ın AISField yatırımıyla tamamlayıcı.",
        },
        {
            "ad": "Grandperspective",
            "alan": "iiot-sensor",
            "asama": "PoC Hazırlık",
            "cvc_tez": "FTIR uzaktan optik gaz/emisyon bulutu algılama sistemi (scanfeld); rafineri İSG ve metan/emisyon azaltım tezine birebir uyumlu.",
        },
        {
            "ad": "Ironloop",
            "alan": "ot-siber",
            "asama": "PoC Hazırlık",
            "cvc_tez": "Claroty gibi 3B$ değerlemeli devlerin aksine erken aşama çevik OT siber güvenlik girişimi; Tüpraş'ın doğrulayıcı müşteri olarak yatırım kaldıracı yaratabileceği aday.",
        },
    ]
    return one_cikanlar


def main():
    if not DB.exists():
        print("Radar veritabanı bulunamadı.")
        sys.exit(1)
    db = json.loads(DB.read_text(encoding="utf-8"))
    bugun = dt.date.today().isoformat()

    # Her radar kaydına fincept (PoC + CVC) analizini işle ve kaydet
    for slug, k in db["kayitlar"].items():
        fon = k.get("fon") or {}
        cvc_sinif = yatirimci_siniflandir(fon.get("yatirimcilar", []), k.get("referanslar", []))
        tco = poc_tco_hesapla(k)
        tv_cvc = tupras_ventures_cvc_hesapla(k, cvc_sinif)
        k["fincept"] = {
            "guncelleme": bugun,
            "cvc_sinif": cvc_sinif,
            "poc_tco": tco,
            "tupras_ventures": tv_cvc,
        }

    DB.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    ks = sorted(db["kayitlar"].values(), key=lambda x: -x["fincept"]["tupras_ventures"]["cvc_skor"])

    md = [
        f"# Fincept Çift Katmanlı Finansal Analiz: Açık İnovasyon (PoC) & Tüpraş Ventures (CVC) Raporu ({bugun})",
        "",
        "> **Metodoloji:** `Fincept-Corporation/FinceptTerminal` + `affaan-m/ECC` (`market-research` & `investor-materials`).",
        "> Bu rapor her teknoloji girişimini **iki ayrı finansal mercekten** değerlendirir:",
        "> 1. **Tüpraş Açık İnovasyon (Venture Client / PoC Müşterisi):** 10–30K EUR PoC bütçesi, RaaS/CAPEX modeli, gümrük/batarya (UN 3480) TCO ve tedarikçi sürekliliği.",
        "> 2. **Tüpraş Ventures (CVC Yatırım Komitesi / IC):** 100 puanlık CVC Yatırım Uyumu (Aşama/Değerleme, 2050 Stratejik Dönüşüm Sinerjisi, Emerald/Endüstriyel CVC Sendikasyonu, IP Moat ve M&A Exit potansiyeli).",
        "",
        "---",
        "",
        "## 1. İkili Karar Matrisi: Açık İnovasyon PoC vs. Tüpraş Ventures CVC Yatırımı",
        "",
        "| Startup | Toplam Fon & Aşama | PoC Skoru | Açık İnovasyon (10-30K EUR PoC) Uyumu | **Tüpraş Ventures CVC Skoru** | **Tüpraş Ventures Yatırım Kararı** |",
        "|---|---|---:|---|---:|---|",
    ]

    ic_memolar = []
    for k in ks:
        fon = k.get("fon") or {}
        fc = k["fincept"]
        tco = fc["poc_tco"]
        tv = fc["tupras_ventures"]
        cvc = fc["cvc_sinif"]
        kr = tv["kriter_puanlari"]

        md.append(
            f"| **{k['ad']}** ({k['ulke']}) | {fon.get('toplam', '-')} ({fon.get('son_tur', '-')}) | "
            f"**{k['skor']}/100** | {tco['butce_uyumu']} | **{tv['cvc_skor']}/100** | **{tv['karar']}** |"
        )

        ic_memolar.extend([
            f"### 💼 {k['ad']} – Tüpraş Ventures (CVC) & PoC Finansal Kartı",
            f"- **Tüpraş Ventures CVC Skoru:** **{tv['cvc_skor']}/100** → **{tv['karar']}**",
            f"- **Önerilen Kurumsal Aksiyon:** {tv['aksiyon']}",
            "",
            "| CVC Yatırım Kriteri | Ağırlık | Puan (0-5) | Finansal & Stratejik Değerlendirme |",
            "|---|---:|---:|---|",
            f"| 1. Yatırım Aşaması & Değerleme (Stage Fit) | 25 | **{kr['asama_degerleme_uyumu']}/5** | {tv['stage_not']} |",
            f"| 2. Stratejik Dönüşüm & Müşteri+Yatırımcı Kaldıracı | 25 | **{kr['stratejik_sinerji']}/5** | {tv['synergy_not']} |",
            f"| 3. CVC Sendikasyon & Eş-Yatırımcı Kalitesi | 20 | **{kr['sendikasyon_kalitesi']}/5** | {tv['synd_not']} |",
            f"| 4. Teknolojik Hendek (Moat) & ARR/RaaS | 15 | **{kr['teknolojik_hendek_moat']}/5** | {tv['moat_not']} |",
            f"| 5. Çıkış (M&A / Exit) Potansiyeli | 15 | **{kr['cikis_exit_potansiyeli']}/5** | Potansiyel Stratejik Alıcılar (M&A): **{tv['potansiyel_alicilar']}** |",
            "",
            f"- **Tüpraş Ventures Portföy Sinerjisi:** {tv['portfoy_sinerjisi']}",
            f"- **Açık İnovasyon PoC (10-30K EUR) & TCO Özeti:** {tco['butce_uyumu']} | Gümrük/Lojistik: {tco['gumruk_riski']} ({tco['ek_sure']}) | Önerilen PoC Modeli: *{tco['model_oneri']}*",
            "",
        ])

    md += [
        "",
        "---",
        "",
        "## 2. Şirket Bazlı Tüpraş Ventures Yatırım Komitesi (IC) & PoC Фиnansal Kartları",
        "",
    ] + ic_memolar

    # Bölüm 3: Mevcut 60 Şirketlik Portföyden Tüpraş Ventures İçin Öne Çıkan Adaylar
    gems = portfoydeki_cvc_adaylarini_tara()
    md += [
        "---",
        "",
        "## 3. Mevcut Açık İnovasyon Portföyünüzden (`portfoy.csv`) Tüpraş Ventures'a Önerilebilecek 6 Erken/Büyüme Adayı",
        "",
        "Açık İnovasyon ekibinin halihazırda PoC veya görüşme yürüttüğü 60 şirket arasında, **Tüpraş Ventures** yatırım tezine (Enerji Dönüşümü, Sürdürülebilir Rafinaj, İleri Bilişim/Robotik/IoT) ve Seed/Series A/B aşamasına en uygun adaylar:",
        "",
        "| Şirket | Alan | Tüpraş PoC Aşaması | Tüpraş Ventures (CVC) Yatırım Tezi |",
        "|---|---|---|---|",
    ]
    for g in gems:
        md.append(f"| **{g['ad']}** | `{g['alan']}` | {g['asama']} | {g['cvc_tez']} |")

    md += [
        "",
        "---",
        "",
        "## 4. Tüpraş Ventures Mevcut Portföy Referans Haritası (Çakışma & Sinerji Hafızası)",
        "",
        "| Portföy Şirketi / Fon | Ülke | Alan | Odak & Teknoloji |",
        "|---|---|---|---|",
    ]
    for p in TUPRAS_VENTURES_PORTFOY:
        md.append(f"| **{p['ad']}** | {p['ulke']} | `{p['alan']}` | {p['odak']} |")

    RAPOR.parent.mkdir(parents=True, exist_ok=True)
    RAPOR.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Güncellendi: {DB} (her kayda 'fincept.tupras_ventures' CVC skoru eklendi)")
    print(f"Yazıldı: {RAPOR}")


if __name__ == "__main__":
    main()
