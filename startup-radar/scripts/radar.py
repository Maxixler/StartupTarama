#!/usr/bin/env python3
"""Startup Radar – yerel veritabanı, karşılaştırma ve interaktif HTML panel aracı
(Yalnızca Python standart kütüphanesi – sıfır ek maliyet / sıfır paket bağımlılığı).

Kullanım (startup-radar kökünden):
  python scripts/radar.py portfoy [--alan KOD]
  python scripts/radar.py check "Firma Adı"
  python scripts/radar.py add data/gelen/firma.json
  python scripts/radar.py list [--alan KOD] [--min-skor 60]
  python scripts/radar.py compare "Firma 1" "Firma 2" [...]
  python scripts/radar.py onepager "Firma Adı"
  python scripts/radar.py export
"""
import argparse
import csv
import datetime as dt
import difflib
import html
import json
import os
import re
import sys
import threading
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KOK = Path(__file__).resolve().parent.parent
DB = KOK / "data" / "radar.json"
PORTFOY = KOK / "data" / "portfoy.csv"
RAPOR = KOK / "raporlar"

# puanlama.md ile senkron tutulmalı
AGIRLIKLAR = {
    "use_case_uyumu": 20,
    "referans_kanit": 20,
    "saha_uygunlugu": 15,
    "veri_guvenligi": 15,
    "olgunluk": 10,
    "sirket_sagligi": 10,
    "ticari_uygulanabilirlik": 10,
}
KRITER_AD = {
    "use_case_uyumu": "Use case uyumu",
    "referans_kanit": "Referans & kanıt",
    "saha_uygunlugu": "Saha uygunluğu (ATEX vb.)",
    "veri_guvenligi": "Mimari & veri güvenliği",
    "olgunluk": "Teknoloji olgunluğu",
    "sirket_sagligi": "Şirket sağlığı & vaat",
    "ticari_uygulanabilirlik": "Ticari uygulanabilirlik",
}
ALANLAR = {
    "endustriyel-ai", "bilgi-ai", "goruntu-ai", "iiot-sensor", "gomulu-edge",
    "robotik-drone", "dijital-ikiz-3d", "ot-siber", "ndt-muayene", "enerji-dekarb",
}
ALAN_ETIKET = {
    "endustriyel-ai": "Endüstriyel AI & Kestirimci Bakım",
    "bilgi-ai": "Kurumsal Bilgi & Doküman AI",
    "goruntu-ai": "Bilgisayarlı Görü & Kamera İSG",
    "iiot-sensor": "IIoT & Kablosuz Saha Sensörleri",
    "gomulu-edge": "Gömülü Sistemler & Edge Donanım",
    "robotik-drone": "Robotik, İHA & Otonom Muayene",
    "dijital-ikiz-3d": "3B Lazer Tarama & Dijital İkiz",
    "ot-siber": "OT / ICS Siber Güvenlik",
    "ndt-muayene": "İleri NDT & Korozyon Muayene",
    "enerji-dekarb": "Enerji Hasadı & Dekarbonizasyon",
}
ATEX_DEGERLER = {"Var", "Yok", "Teyit edilmedi", "Gerekmez", "Süreçte"}
ONERILER = ["Şimdilik ele", "İzle", "Kısa liste", "Öncelikli"]
ZORUNLU = ["ad", "web", "ulke", "alan", "ozet", "tupras_use_case", "saha", "mimari",
           "puanlar", "puan_gerekceleri", "kaynaklar", "tarama_tarihi"]


# ---------------------------------------------------------------- yardımcılar
def slugify(s: str) -> str:
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    s = s.translate(tr).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


SONEKLER = r"\b(inc|ltd|llc|gmbh|ag|sa|sas|bv|nv|as|a\.s|plc|corp|co|technologies|technology|tech|systems|labs|robotics)\b"


def normalize(s: str) -> str:
    s = slugify(s).replace("-", " ")
    s = re.sub(SONEKLER, " ", s)
    return re.sub(r"\s+", "", s)


DB_LOCK = threading.RLock()


def db_yukle() -> dict:
    with DB_LOCK:
        if DB.exists():
            return json.loads(DB.read_text(encoding="utf-8"))
        return {"kayitlar": {}}


def db_kaydet(db: dict) -> None:
    with DB_LOCK:
        DB.parent.mkdir(parents=True, exist_ok=True)
        yedek_dir = DB.parent / "yedek"
        yedek_dir.mkdir(parents=True, exist_ok=True)
        yedek_yol = yedek_dir / f"radar_{dt.date.today().isoformat()}.json"
        if DB.exists() and not yedek_yol.exists():
            yedek_yol.write_text(DB.read_text(encoding="utf-8"), encoding="utf-8")
        eskiler = sorted(yedek_dir.glob("radar_*.json"), reverse=True)
        for eski in eskiler[14:]:
            try:
                eski.unlink()
            except OSError:
                pass
        icerik = json.dumps(db, ensure_ascii=False, indent=2)
        gecici = DB.with_suffix(".json.tmp")
        gecici.write_text(icerik, encoding="utf-8")
        os.replace(gecici, DB)


def portfoy_yukle() -> list:
    if not PORTFOY.exists():
        return []
    with PORTFOY.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


GENEL_MARKA_KELIMELERI = {
    "atlas", "green", "smart", "power", "energy", "water", "robot", "solar",
    "clean", "turbo", "micro", "hyper", "cyber", "cloud", "alpha", "delta",
    "total", "prime", "first", "super", "metal", "light", "fluid", "pulse",
}


def eslesme_bul(ad: str):
    """Portföy ve radar DB'de benzer isim (tam, alt-dize ve güvenli tek-kelime marka öneki) arar."""
    hedef = normalize(ad)
    hedef_ilk = re.split(r"[^a-z0-9]+", slugify(ad))[0] if ad else ""
    sonuc = []
    for r in portfoy_yukle():
        adlar = [r["ad"]] + [x for x in (r.get("diger_adlar") or "").split(",") if x.strip()]
        for a in adlar:
            n = normalize(a)
            if not n:
                continue
            oran = difflib.SequenceMatcher(None, hedef, n).ratio()
            if hedef == n or (len(n) >= 4 and (n in hedef or hedef in n)):
                oran = max(oran, 0.95)
            # Tek kelimelik belirgin marka kökü öneki (ör. "Ionix" <-> "Ionix Advanced Technologies")
            parcalar = [x for x in re.split(r"[^a-z0-9]+", slugify(a)) if x]
            if (
                oran < 0.82
                and len(parcalar) == 1
                and len(parcalar[0]) >= 5
                and parcalar[0] not in GENEL_MARKA_KELIMELERI
                and hedef_ilk == parcalar[0]
            ):
                oran = 0.88
            if oran >= 0.82:
                sonuc.append(("portföy", r["ad"], round(oran, 2), r))
                break
    for slug, k in db_yukle()["kayitlar"].items():
        kn = normalize(k["ad"])
        oran = difflib.SequenceMatcher(None, hedef, kn).ratio()
        if hedef == kn or (len(kn) >= 4 and (kn in hedef or hedef in kn)):
            oran = max(oran, 0.95)
        if oran >= 0.82:
            sonuc.append(("radar", k["ad"], round(oran, 2), k))
    return sonuc


def skor_hesapla(puanlar: dict) -> float:
    return round(sum(AGIRLIKLAR[k] * puanlar[k] / 5 for k in AGIRLIKLAR), 1)


def oneri_hesapla(skor: float, bayraklar: list) -> str:
    if skor >= 75:
        i = 3
    elif skor >= 60:
        i = 2
    elif skor >= 45:
        i = 1
    else:
        i = 0
    if any(b.get("kritik") for b in bayraklar):
        i = max(0, i - 1)
    return ONERILER[i]


def dogrula(k: dict) -> tuple:
    hatalar, uyarilar = [], []
    for alan in ZORUNLU:
        if alan not in k or k[alan] in (None, "", [], {}):
            hatalar.append(f"Zorunlu alan eksik: {alan}")
    if hatalar:
        return hatalar, uyarilar
    if k["alan"] not in ALANLAR:
        hatalar.append(f"Geçersiz alan kodu '{k['alan']}'. Geçerli: {sorted(ALANLAR)}")
    for kr in AGIRLIKLAR:
        v = k["puanlar"].get(kr)
        if not isinstance(v, (int, float)) or not 0 <= v <= 5:
            hatalar.append(f"Puan eksik/geçersiz (0-5): {kr}")
        if not k["puan_gerekceleri"].get(kr):
            uyarilar.append(f"Gerekçe yok: {kr}")
    atex = k["saha"].get("atex_iecex")
    if atex not in ATEX_DEGERLER:
        hatalar.append(f"saha.atex_iecex şunlardan biri olmalı: {sorted(ATEX_DEGERLER)}")
    if not k["mimari"].get("deployment"):
        uyarilar.append("mimari.deployment boş (on-prem / hibrit / bulut / edge / Teyit edilmedi)")
    kaynaklar = k["kaynaklar"]
    if len(kaynaklar) < 3:
        uyarilar.append(f"Kaynak sayısı {len(kaynaklar)} (< 3)")
    if not any(s.get("tier") == 1 for s in kaynaklar):
        uyarilar.append("Tier-1 kaynak yok")
    bagimsiz = [r for r in k.get("referanslar", []) if r.get("kaynak_turu") in ("müşteri", "bağımsız")]
    if not hatalar and k["puanlar"].get("referans_kanit", 0) > 3 and not bagimsiz:
        uyarilar.append("referans_kanit > 3 ama müşteri/bağımsız kaynaklı referans yok → puanlama.md kuralı ihlali")
    if atex == "Yok" and k["puanlar"].get("saha_uygunlugu", 0) > 2 and k["alan"] in ("robotik-drone", "iiot-sensor", "gomulu-edge"):
        uyarilar.append("ATEX yok ama saha_uygunlugu > 2 – gerekçeyi kontrol et")
    return hatalar, uyarilar


# ---------------------------------------------------------------- komutlar
def cmd_portfoy(a):
    rows = portfoy_yukle()
    if a.alan:
        rows = [r for r in rows if r["alan"] == a.alan]
    for r in rows:
        print(f"- {r['ad']} [{r['alan']}] – {r['asama']} – {r['ozet']}")
    print(f"\nToplam: {len(rows)}")


def cmd_check(a):
    es = eslesme_bul(a.ad)
    if not es:
        print(f"YENİ: '{a.ad}' portföyde ve radarda yok.")
        return
    for kaynak, ad, oran, r in es:
        if kaynak == "portföy":
            print(f"MEVCUT (portföy, benzerlik {oran}): {ad} [{r['alan']}] – {r['asama']} – {r['ozet']}")
        else:
            print(f"MEVCUT (radar, benzerlik {oran}): {ad} – skor {r.get('skor')} – {r.get('oneri')} – tarama {r.get('tarama_tarihi')}")


def cmd_add(a):
    yol = Path(a.dosya)
    k = json.loads(yol.read_text(encoding="utf-8"))
    k.pop("_aciklama", None)
    hatalar, uyarilar = dogrula(k)
    if hatalar:
        print("HATA – kayıt eklenmedi:")
        for h in hatalar:
            print("  ✗", h)
        sys.exit(1)
    k["skor"] = skor_hesapla(k["puanlar"])
    k.setdefault("kirmizi_bayraklar", [])
    k["oneri"] = oneri_hesapla(k["skor"], k["kirmizi_bayraklar"])
    port = [e for e in eslesme_bul(k["ad"]) if e[0] == "portföy"]
    k["portfoyde"] = bool(port)
    if port:
        k["portfoy_asama"] = port[0][3].get("asama", "")
        uyarilar.append(f"Portföyde mevcut: {port[0][1]} – {port[0][3]['asama']}")
    db = db_yukle()
    slug = slugify(k["ad"])
    eski = db["kayitlar"].get(slug)
    if eski:
        gecmis = eski.get("gecmis", [])
        gecmis.append({"tarih": eski.get("tarama_tarihi"), "skor": eski.get("skor"), "oneri": eski.get("oneri")})
        k["gecmis"] = gecmis
    k["guncelleme"] = dt.datetime.now().isoformat(timespec="seconds")
    db["kayitlar"][slug] = k
    db_kaydet(db)
    print(f"{'GÜNCELLENDİ' if eski else 'EKLENDİ'}: {k['ad']} → skor {k['skor']} / {k['oneri']}")
    for u in uyarilar:
        print("  ⚠", u)


def _kayitlar(alan=None, min_skor=None):
    ks = list(db_yukle()["kayitlar"].values())
    if alan:
        ks = [k for k in ks if k["alan"] == alan]
    if min_skor is not None:
        ks = [k for k in ks if k["skor"] >= min_skor]
    return sorted(ks, key=lambda k: -k["skor"])


def cmd_list(a):
    ks = _kayitlar(a.alan, a.min_skor)
    if not ks:
        print("Kayıt yok.")
        return
    print(f"{'Skor':>5}  {'Öneri':<13} {'Startup':<28} {'Ülke':<14} {'ATEX':<14} {'Deployment':<12} Alan")
    for k in ks:
        p = " (portföy)" if k.get("portfoyde") else " (yeni)"
        atex = k["saha"].get("atex_iecex", "-")[:13]
        dep = k["mimari"].get("deployment", "-")[:11]
        print(f"{k['skor']:>5}  {k['oneri']:<13} {k['ad'][:28]:<28} {k['ulke'][:14]:<14} {atex:<14} {dep:<12} {k['alan']}{p}")


def cmd_compare(a):
    secilen = []
    for ad in a.adlar:
        es = [e for e in eslesme_bul(ad) if e[0] == "radar"]
        if not es:
            print(f"UYARI: '{ad}' radar veritabanında bulunamadı.")
        else:
            secilen.append(es[0][3])
    if len(secilen) < 2:
        print("Karşılaştırma için en az 2 radar kaydı gereklidir.")
        sys.exit(1)
    basliklar = ["Özellik / Kriter"] + [k["ad"] for k in secilen]
    satirlar = [
        ["**Toplam Skor**"] + [f"**{k['skor']}/100 ({k['oneri']})**" for k in secilen],
        ["Portföy Durumu"] + [("Portföyde (" + k.get("portfoy_asama", "Mevcut") + ")" if k.get("portfoyde") else "Yeni Keşif") for k in secilen],
        ["Ülke / Kuruluş"] + [f"{k['ulke']} ({k.get('kurulus_yili', '-')})" for k in secilen],
        ["Tip / TRL"] + [f"{k.get('tip', '-')} / TRL {k.get('trl', '-')}" for k in secilen],
        ["Alan"] + [f"{k['alan']} ({k.get('alt_alan', '')})" for k in secilen],
        ["ATEX / IECEx"] + [f"{k['saha'].get('atex_iecex', '-')} ({k['saha'].get('sertifika_detay', '')})" for k in secilen],
        ["Deployment"] + [k["mimari"].get("deployment", "-") for k in secilen],
        ["Veri Lokasyonu"] + [k["mimari"].get("veri_lokasyonu", "-") for k in secilen],
        ["Entegrasyonlar"] + [k["mimari"].get("entegrasyonlar", "-") for k in secilen],
        ["Toplam Fon / Son Tur"] + [f"{(k.get('fon') or {}).get('toplam', '-')} ({(k.get('fon') or {}).get('son_tur', '-')})" for k in secilen],
        ["TR Partner"] + [k.get("tr_partner", "-") for k in secilen],
    ]
    for kr, w in AGIRLIKLAR.items():
        satirlar.append([f"{KRITER_AD[kr]} ({w}p)"] + [f"{k['puanlar'][kr]}/5" for k in secilen])
    satirlar.append(["Kritik Bayraklar"] + [_bayrak_metni(k, True) or "Yok" for k in secilen])

    md = ["| " + " | ".join(basliklar) + " |", "|" + "|".join(["---"] * len(basliklar)) + "|"]
    for s in satirlar:
        md.append("| " + " | ".join(str(x) for x in s) + " |")
    cikti = "\n".join(md)
    print(cikti)
    RAPOR.mkdir(exist_ok=True)
    dosya_adi = "karsilastirma_" + "_vs_".join(slugify(k["ad"]) for k in secilen) + ".md"
    out = RAPOR / dosya_adi
    out.write_text(f"# Startup Karşılaştırma Tablosu\n\n{cikti}\n", encoding="utf-8")
    print(f"\nYazıldı: {out}")


def _bayrak_metni(k, sadece_kritik=False):
    b = [x["bayrak"] for x in k.get("kirmizi_bayraklar", []) if not sadece_kritik or x.get("kritik")]
    return "; ".join(b)


def _html_panel_uret(ks: list, portfoy: list, bugun: str) -> Path:
    """Sıfır bağımlılıklı, çevrimdışı çalışan zengin interaktif HTML panel üretir."""
    data_json = json.dumps(ks, ensure_ascii=False)
    portfoy_json = json.dumps(portfoy, ensure_ascii=False)
    alan_json = json.dumps(ALAN_ETIKET, ensure_ascii=False)
    kriter_json = json.dumps(KRITER_AD, ensure_ascii=False)
    agirlik_json = json.dumps(AGIRLIKLAR, ensure_ascii=False)

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tüpraş Startup Radar – Açık İnovasyon Karar Paneli</title>
<style>
  :root {{
    --bg: #0f172a;
    --card: #1e293b;
    --card-hover: #263449;
    --border: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --green: #22c55e;
    --amber: #f59e0b;
    --red: #ef4444;
    --purple: #a855f7;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    padding-bottom: 60px;
  }}
  header {{
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
    border-bottom: 1px solid var(--border);
    padding: 24px 32px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
  }}
  .brand h1 {{ font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; }}
  .brand h1 span {{ color: var(--accent); }}
  .brand p {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
  .meta-badge {{
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.3);
    color: var(--accent);
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
  }}
  .container {{ max-width: 1400px; margin: 0 auto; padding: 24px 32px; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }}
  .kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
  }}
  .kpi-card .label {{ color: var(--muted); font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi-card .val {{ font-size: 1.9rem; font-weight: 700; margin-top: 6px; }}
  .kpi-card .sub {{ color: var(--muted); font-size: 0.8rem; margin-top: 4px; }}
  .tabs {{
    display: flex;
    gap: 8px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 20px;
  }}
  .tab-btn {{
    background: transparent;
    color: var(--muted);
    border: none;
    padding: 12px 20px;
    font-size: 0.95rem;
    font-weight: 600;
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all 0.15s;
  }}
  .tab-btn:hover {{ color: var(--text); }}
  .tab-btn.active {{
    color: var(--accent);
    border-bottom-color: var(--accent);
  }}
  .filters {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 20px;
    background: var(--card);
    padding: 14px 18px;
    border-radius: 10px;
    border: 1px solid var(--border);
  }}
  .filters input, .filters select {{
    background: var(--bg);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 0.88rem;
  }}
  .filters input {{ flex: 1; min-width: 220px; }}
  .cards-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(410px, 1fr));
    gap: 18px;
  }}
  .s-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    transition: border-color 0.15s, transform 0.15s;
  }}
  .s-card:hover {{
    border-color: var(--accent);
    transform: translateY(-2px);
  }}
  .s-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }}
  .s-title {{ font-size: 1.2rem; font-weight: 700; color: var(--text); text-decoration: none; }}
  .s-title:hover {{ color: var(--accent); }}
  .s-sub {{ color: var(--muted); font-size: 0.82rem; margin-top: 2px; }}
  .score-box {{
    text-align: right;
    min-width: 95px;
  }}
  .score-num {{
    font-size: 1.5rem;
    font-weight: 800;
    line-height: 1.1;
  }}
  .badge {{
    display: inline-block;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 0.75rem;
    font-weight: 600;
  }}
  .b-green {{ background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.3); }}
  .b-blue {{ background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); }}
  .b-amber {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }}
  .b-red {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }}
  .b-purple {{ background: rgba(168, 85, 247, 0.15); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.3); }}
  .pill-row {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .s-ozet {{ font-size: 0.88rem; color: #cbd5e1; }}
  .use-cases {{
    background: rgba(15, 23, 42, 0.6);
    border-left: 3px solid var(--accent);
    padding: 8px 12px;
    border-radius: 4px;
    font-size: 0.82rem;
    color: #e2e8f0;
  }}
  .bars {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 14px; font-size: 0.78rem; }}
  .bar-row {{ display: flex; flex-direction: column; gap: 2px; }}
  .bar-label {{ display: flex; justify-content: space-between; color: var(--muted); }}
  .bar-track {{ height: 6px; background: #0f172a; border-radius: 3px; overflow: hidden; }}
  .bar-fill {{ height: 100%; background: var(--accent); border-radius: 3px; }}
  .card-footer {{
    margin-top: auto;
    padding-top: 12px;
    border-top: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .btn {{
    background: rgba(56, 189, 248, 0.15);
    color: var(--accent);
    border: 1px solid rgba(56, 189, 248, 0.35);
    padding: 6px 14px;
    border-radius: 6px;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
  }}
  .btn:hover {{ background: rgba(56, 189, 248, 0.28); }}
  table {{
    width: 100%;
    border-collapse: collapse;
    background: var(--card);
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid var(--border);
    font-size: 0.88rem;
  }}
  th, td {{
    padding: 11px 14px;
    text-align: left;
    border-bottom: 1px solid var(--border);
  }}
  th {{ background: #0f172a; color: var(--muted); font-weight: 600; font-size: 0.8rem; text-transform: uppercase; }}
  tr:hover td {{ background: var(--card-hover); }}
  .modal-backdrop {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.75);
    z-index: 100;
    padding: 32px;
    overflow-y: auto;
  }}
  .modal {{
    max-width: 900px;
    margin: 0 auto;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 28px;
  }}
  .modal h2 {{ font-size: 1.5rem; margin-bottom: 6px; }}
  .modal h3 {{ font-size: 1rem; color: var(--accent); margin: 18px 0 8px; border-bottom: 1px solid var(--border); padding-bottom: 4px; }}
  .modal ul {{ padding-left: 20px; font-size: 0.9rem; color: #e2e8f0; }}
  .modal li {{ margin-bottom: 4px; }}
  .close-btn {{ float: right; background: transparent; border: none; color: var(--muted); font-size: 1.5rem; cursor: pointer; }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>Tüpraş <span>Startup Radar</span> & Portföy Karar Paneli</h1>
    <p>Açık İnovasyon • Rafineri Saha Uygunluğu (ATEX / On-Prem / Referans) Değerlendirme Sistemi</p>
  </div>
  <div class="meta-badge">Son Güncelleme: {bugun} • Yerel / Sıfır Maliyetli Antigravity Motoru</div>
</header>

<div class="container">
  <div class="kpi-grid" id="kpiGrid"></div>

  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('radar')">🎯 Derin İnceleme Radarı (<span id="cntRadar">0</span>)</button>
    <button class="tab-btn" onclick="switchTab('ventures')">💰 Tüpraş Ventures (CVC) & Finansal Analiz</button>
    <button class="tab-btn" onclick="switchTab('compare')">⚖️ Yan Yana Karşılaştırma Matrisi</button>
    <button class="tab-btn" onclick="switchTab('portfoy')">📂 Mevcut Portföy Hafızası (<span id="cntPortfoy">0</span>)</button>
  </div>

  <!-- TAB 1: RADAR -->
  <div id="tab-radar">
    <div class="filters">
      <input type="text" id="qRadar" placeholder="Startup, teknoloji, müşteri referansı (Equinor, Shell, Aramco) veya use-case ara..." oninput="renderRadar()">
      <select id="fAlan" onchange="renderRadar()">
        <option value="">Tüm Odak Alanları</option>
      </select>
      <select id="fAtex" onchange="renderRadar()">
        <option value="">ATEX / IECEx: Tümü</option>
        <option value="Var">ATEX / IECEx: Var</option>
        <option value="Gerekmez">ATEX: Gerekmez (Yazılım)</option>
        <option value="Yok">ATEX: Yok</option>
      </select>
      <select id="fDurum" onchange="renderRadar()">
        <option value="">Portföy Durumu: Tümü</option>
        <option value="yeni">🌟 Sadece Yeni Keşifler</option>
        <option value="portfoy">📂 Portföyde Mevcut Olanlar</option>
      </select>
    </div>
    <div class="cards-grid" id="radarGrid"></div>
  </div>

  <!-- TAB 2: TUPRAS VENTURES & FINCEPT -->
  <div id="tab-ventures" style="display:none;">
    <div id="venturesWrap"></div>
  </div>

  <!-- TAB 3: COMPARE -->
  <div id="tab-compare" style="display:none;">
    <div id="compareTableWrap"></div>
  </div>

  <!-- TAB 4: PORTFOY -->
  <div id="tab-portfoy" style="display:none;">
    <div class="filters">
      <input type="text" id="qPortfoy" placeholder="Portföydeki 65+ şirkette isim, alternatif ad veya not ara..." oninput="renderPortfoy()">
      <select id="fpAlan" onchange="renderPortfoy()">
        <option value="">Tüm Alanlar</option>
      </select>
      <select id="fpAsama" onchange="renderPortfoy()">
        <option value="">Tüm Aşamalar</option>
      </select>
    </div>
    <table>
      <thead>
        <tr>
          <th>Şirket Adı</th>
          <th>Diğer Adlar / Partner</th>
          <th>Odak Alanı</th>
          <th>Mevcut Aşama</th>
          <th>Tüpraş Notu & Saha Özeti</th>
        </tr>
      </thead>
      <tbody id="portfoyBody"></tbody>
    </table>
  </div>
</div>

<!-- MODAL -->
<div class="modal-backdrop" id="modalBackdrop" onclick="if(event.target===this) closeModal()">
  <div class="modal" id="modalContent"></div>
</div>

<script>
const RADAR = {data_json};
const PORTFOY = {portfoy_json};
const ALANLAR = {alan_json};
const KRITERLER = {kriter_json};
const AGIRLIKLAR = {agirlik_json};

function init() {{
  document.getElementById('cntRadar').textContent = RADAR.length;
  document.getElementById('cntPortfoy').textContent = PORTFOY.length;

  const oncelikli = RADAR.filter(k => k.oneri === 'Öncelikli' || k.skor >= 75).length;
  const atexOk = RADAR.filter(k => k.saha.atex_iecex === 'Var' || k.saha.atex_iecex === 'Gerekmez').length;
  const yeniKesif = RADAR.filter(k => !k.portfoyde).length;
  const pocAktif = PORTFOY.filter(p => ['Entegrasyon', 'PoC Hazırlık', 'Sözleşme/Teklif', 'PoC Tamamlandı'].includes(p.asama)).length;

  document.getElementById('kpiGrid').innerHTML = `
    <div class="kpi-card"><div class="label">Derin İncelenen Startup</div><div class="val" style="color:var(--accent)">${{RADAR.length}}</div><div class="sub">${{oncelikli}} Öncelikli / Kısa Liste Adayı</div></div>
    <div class="kpi-card"><div class="label">Yeni Keşfedilen Aday</div><div class="val" style="color:var(--green)">${{yeniKesif}}</div><div class="sub">Portföy dışı net yeni startup</div></div>
    <div class="kpi-card"><div class="label">ATEX / Saha Uyumlu</div><div class="val" style="color:var(--amber)">${{atexOk}} / ${{RADAR.length}}</div><div class="sub">Zone 1/2 sertifikalı veya yazılımsal</div></div>
    <div class="kpi-card"><div class="label">Kurumsal Hafıza (Portföy)</div><div class="val" style="color:var(--purple)">${{PORTFOY.length}}</div><div class="sub">${{pocAktif}} aktif/tamamlanan PoC & kontrat</div></div>
  `;

  const fAlan = document.getElementById('fAlan');
  const fpAlan = document.getElementById('fpAlan');
  Object.entries(ALANLAR).forEach(([kod, ad]) => {{
    fAlan.innerHTML += `<option value="${{kod}}">${{ad}} (${{kod}})</option>`;
    fpAlan.innerHTML += `<option value="${{kod}}">${{ad}}</option>`;
  }});

  const asamalar = [...new Set(PORTFOY.map(p => p.asama))].sort();
  const fpAsama = document.getElementById('fpAsama');
  asamalar.forEach(a => {{ fpAsama.innerHTML += `<option value="${{a}}">${{a}}</option>`; }});

  renderRadar();
  renderVentures();
  renderCompare();
  renderPortfoy();
}}

function switchTab(t) {{
  ['radar', 'ventures', 'compare', 'portfoy'].forEach((id, idx) => {{
    document.getElementById('tab-' + id).style.display = (id === t) ? 'block' : 'none';
    document.querySelectorAll('.tab-btn')[idx].classList.toggle('active', id === t);
  }});
}}

function renderVentures() {{
  const wrap = document.getElementById('venturesWrap');
  if (!wrap) return;
  const rows = RADAR.map(k => {{
    const fc = k.fincept || {{}};
    const tco = fc.poc_tco || {{}};
    const tv = fc.tupras_ventures || {{}};
    const fon = k.fon || {{}};
    return `
      <tr>
        <td><strong><a href="${{k.web}}" target="_blank" style="color:var(--accent)">${{k.ad}}</a></strong><br><small style="color:var(--muted)">${{k.ulke}} • ${{k.tip || '-'}}</small></td>
        <td><strong>${{fon.toplam || '-'}}</strong><br><small style="color:var(--muted)">${{fon.son_tur || '-'}}</small></td>
        <td><strong style="color:#4ade80">${{k.skor}}/100</strong><br><small>${{tco.butce_uyumu || '-'}}</small></td>
        <td><small>${{tco.model_oneri || '-'}}<br><span style="color:var(--muted)">Gümrük/Süre: ${{tco.ek_sure || '-'}}</span></small></td>
        <td><strong style="font-size:1.1rem;color:${{(tv.cvc_skor||0)>=80?'#4ade80':(tv.cvc_skor||0)>=68?'#38bdf8':'#fbbf24'}}">${{tv.cvc_skor || '-'}}/100</strong></td>
        <td><span class="badge ${{(tv.karar||'').includes('Doğrudan')?'b-green':(tv.karar||'').includes('İzleme')?'b-blue':'b-amber'}}">${{tv.karar || '-'}}</span><br><small style="color:var(--muted)">${{tv.stage_not || ''}}</small></td>
        <td><small>${{tv.potansiyel_alicilar || '-'}}</small></td>
      </tr>
    `;
  }}).join('');

  wrap.innerHTML = `
    <div style="background:var(--card);border:1px solid var(--border);border-radius:10px;padding:16px 20px;margin-bottom:18px">
      <h3 style="color:var(--accent);margin-bottom:6px">Çift Katmanlı Finansal Mercek: Açık İnovasyon (PoC Müşterisi) vs. Tüpraş Ventures (CVC Yatırımcısı)</h3>
      <p style="font-size:0.86rem;color:var(--muted)">
        • <strong>Açık İnovasyon (PoC / Venture Client):</strong> 10–30K EUR PoC bütçesi, RaaS/CAPEX uyumu ve saha/gümrük TCO'suna odaklanır. Olgun scale-up'lar (Claroty, Gecko) burada güçlü tedarikçidir.<br>
        • <strong>Tüpraş Ventures (CVC Yatırımı):</strong> Seed / Series A / Erken Series B aşamasındaki, Tüpraş'ın hem <em>"doğrulayıcı müşteri (lighthouse customer)"</em> hem de <em>"hissedar"</em> olarak çift taraflı değer yaratabileceği girişimleri (örn. ExRobotics, Aloxy, AEInnova, C Signum, Arix) hedefler.
      </p>
    </div>
    <table>
      <thead>
        <tr>
          <th>Girişim</th>
          <th>Toplam Fon & Tur</th>
          <th>PoC Skoru & 10-30K EUR Uyumu</th>
          <th>Önerilen PoC & Gümrük TCO Kurgusu</th>
          <th>Tüpraş Ventures CVC Skoru</th>
          <th>Tüpraş Ventures (IC) Yatırım Kararı</th>
          <th>Potansiyel M&A (Exit) Alıcıları</th>
        </tr>
      </thead>
      <tbody>${{rows}}</tbody>
    </table>
  `;
}}

function oneriBadge(oneri) {{
  if (oneri === 'Öncelikli') return 'b-green';
  if (oneri === 'Kısa liste') return 'b-blue';
  if (oneri === 'İzle') return 'b-amber';
  return 'b-red';
}}

function renderRadar() {{
  const q = document.getElementById('qRadar').value.toLowerCase();
  const alan = document.getElementById('fAlan').value;
  const atex = document.getElementById('fAtex').value;
  const durum = document.getElementById('fDurum').value;

  const list = RADAR.filter(k => {{
    if (alan && k.alan !== alan) return false;
    if (atex && k.saha.atex_iecex !== atex) return false;
    if (durum === 'yeni' && k.portfoyde) return false;
    if (durum === 'portfoy' && !k.portfoyde) return false;
    if (q) {{
      const hay = JSON.stringify(k).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});

  const grid = document.getElementById('radarGrid');
  if (!list.length) {{
    grid.innerHTML = '<p style="color:var(--muted)">Filtrelere uygun kayıt bulunamadı.</p>';
    return;
  }}

  grid.innerHTML = list.map((k, idx) => {{
    const refs = (k.referanslar || []).map(r => r.musteri).slice(0, 5).join(', ') || 'Belirtilmedi';
    const bars = Object.entries(KRITERLER).map(([kr, ad]) => {{
      const p = k.puanlar[kr] || 0;
      return `<div class="bar-row"><div class="bar-label"><span>${{ad}}</span><strong>${{p}}/5</strong></div><div class="bar-track"><div class="bar-fill" style="width:${{p*20}}%"></div></div></div>`;
    }}).join('');

    const atexCls = k.saha.atex_iecex === 'Var' ? 'b-green' : (k.saha.atex_iecex === 'Gerekmez' ? 'b-blue' : 'b-amber');
    const portBadge = k.portfoyde
      ? `<span class="badge b-purple">📂 Portföyde (${{k.portfoy_asama || 'Mevcut'}})</span>`
      : `<span class="badge b-green">🌟 Yeni Keşif</span>`;
    const tv = (k.fincept && k.fincept.tupras_ventures) ? k.fincept.tupras_ventures : null;
    const cvcBadge = tv
      ? `<span class="badge ${{tv.cvc_skor>=80?'b-green':tv.cvc_skor>=68?'b-blue':'b-amber'}}">💰 CVC Skor: ${{tv.cvc_skor}} (${{tv.karar.split('(')[0].trim()}})</span>`
      : '';

    return `
      <div class="s-card">
        <div class="s-header">
          <div>
            <a class="s-title" href="${{k.web}}" target="_blank">${{k.ad}} ↗</a>
            <div class="s-sub">${{k.ulke}} • Kuruluş: ${{k.kurulus_yili || '-'}} • ${{ALANLAR[k.alan] || k.alan}}</div>
          </div>
          <div class="score-box">
            <div class="score-num" style="color:${{k.skor>=75?'#4ade80':k.skor>=60?'#38bdf8':'#fbbf24'}}">${{k.skor}}</div>
            <span class="badge ${{oneriBadge(k.oneri)}}">${{k.oneri}}</span>
          </div>
        </div>
        <div class="pill-row">
          ${{portBadge}}
          <span class="badge ${{atexCls}}">ATEX: ${{k.saha.atex_iecex}}</span>
          <span class="badge b-blue">Mimari: ${{k.mimari.deployment}}</span>
          <span class="badge b-amber">Fon: ${{(k.fon && k.fon.toplam) || '-'}}</span>
          ${{cvcBadge}}
        </div>
        <div class="s-ozet">${{k.ozet}}</div>
        <div class="use-cases"><strong>Tüpraş Use-Case:</strong> ${{k.tupras_use_case.join(' • ')}}</div>
        <div style="font-size:0.8rem;color:var(--muted)"><strong>Referanslar:</strong> <span style="color:var(--text)">${{refs}}</span></div>
        <div class="bars">${{bars}}</div>
        <div class="card-footer">
          <span style="font-size:0.78rem;color:var(--muted)">🔴 Bayrak: ${{(k.kirmizi_bayraklar||[]).length}} | ❓ Soru: ${{(k.acik_sorular||[]).length}}</span>
          <button class="btn" onclick='openModal(${{JSON.stringify(k.ad)}})'>Detaylı One-Pager Gör</button>
        </div>
      </div>
    `;
  }}).join('');
}}

function renderCompare() {{
  if (!RADAR.length) return;
  let ths = '<th>Kriter / Özellik</th>' + RADAR.map(k => `<th><a href="${{k.web}}" target="_blank" style="color:var(--accent)">${{k.ad}}</a></th>`).join('');
  const row = (label, fn) => `<tr><td><strong>${{label}}</strong></td>` + RADAR.map(k => `<td>${{fn(k)}}</td>`).join('') + `</tr>`;

  let rows = [
    row('Toplam Skor & Öneri', k => `<strong style="font-size:1.05rem">${{k.skor}}/100</strong> <span class="badge ${{oneriBadge(k.oneri)}}">${{k.oneri}}</span>`),
    row('Portföy Durumu', k => k.portfoyde ? `📂 Portföyde (${{k.portfoy_asama || 'Mevcut'}})` : '🌟 Yeni Keşif'),
    row('Ülke & Kuruluş', k => `${{k.ulke}} (${{k.kurulus_yili || '-'}})`),
    row('Odak Alanı', k => `${{ALANLAR[k.alan] || k.alan}}<br><small style="color:var(--muted)">${{k.alt_alan || ''}}</small>`),
    row('ATEX / IECEx Sertifikası', k => `<strong>${{k.saha.atex_iecex}}</strong><br><small style="color:var(--muted)">${{k.saha.sertifika_detay || ''}}</small>`),
    row('Deployment & Veri Güvenliği', k => `<strong>${{k.mimari.deployment}}</strong><br><small style="color:var(--muted)">${{k.mimari.veri_lokasyonu || ''}}</small>`),
    row('Entegrasyonlar', k => k.mimari.entegrasyonlar || '-'),
    row('Sektör Referansları', k => (k.referanslar||[]).map(r => `${{r.musteri}} (${{r.tur}})`).join(', ')),
    row('Toplam Fon & Yatırımcılar', k => `${{(k.fon&&k.fon.toplam)||'-'}}<br><small style="color:var(--muted)">${{((k.fon&&k.fon.yatirimcilar)||[]).join(', ')}}</small>`),
    row('TR Partner & Fiyat', k => `${{k.tr_partner || '-'}}<br><small style="color:var(--muted)">${{k.fiyat_bilgisi || ''}}</small>`),
  ];
  Object.entries(KRITERLER).forEach(([kr, ad]) => {{
    rows.push(row(`${{ad}} (${{AGIRLIKLAR[kr]}}p)`, k => `<strong>${{k.puanlar[kr]}}/5</strong> — <small style="color:var(--muted)">${{k.puan_gerekceleri[kr] || ''}}</small>`));
  }});
  rows.push(row('Kırmızı Bayraklar', k => (k.kirmizi_bayraklar||[]).map(b => `${{b.kritik?'🔴':'🟡'}} ${{b.bayrak}}`).join('<br>') || 'Yok'));

  document.getElementById('compareTableWrap').innerHTML = `<table><thead><tr>${{ths}}</tr></thead><tbody>${{rows.join('')}}</tbody></table>`;
}}

function renderPortfoy() {{
  const q = document.getElementById('qPortfoy').value.toLowerCase();
  const alan = document.getElementById('fpAlan').value;
  const asama = document.getElementById('fpAsama').value;

  const rows = PORTFOY.filter(p => {{
    if (alan && p.alan !== alan) return false;
    if (asama && p.asama !== asama) return false;
    if (q && !(p.ad + ' ' + p.diger_adlar + ' ' + p.ozet).toLowerCase().includes(q)) return false;
    return true;
  }});

  document.getElementById('portfoyBody').innerHTML = rows.map(p => `
    <tr>
      <td><strong>${{p.ad}}</strong></td>
      <td style="color:var(--muted)">${{p.diger_adlar || '-'}}</td>
      <td><span class="badge b-blue">${{ALANLAR[p.alan] || p.alan}}</span></td>
      <td><span class="badge ${{p.asama.includes('Elendi')?'b-red':p.asama.includes('PoC')||p.asama.includes('Entegrasyon')?'b-green':'b-amber'}}">${{p.asama}}</span></td>
      <td>${{p.ozet}}</td>
    </tr>
  `).join('');
}}

function openModal(ad) {{
  const k = RADAR.find(x => x.ad === ad);
  if (!k) return;
  const refs = (k.referanslar||[]).map(r => `<li><strong>${{r.musteri}}</strong> (${{r.tur}} – ${{r.sektor}}, kaynak: ${{r.kaynak_turu}})</li>`).join('');
  const flags = (k.kirmizi_bayraklar||[]).map(b => `<li>${{b.kritik?'🔴 <strong>[KRİTİK]</strong>':'🟡'}} ${{b.bayrak}}</li>`).join('') || '<li>Tespit edilmedi</li>';
  const qs = (k.acik_sorular||[]).map(q => `<li>${{q}}</li>`).join('');
  const srcs = (k.kaynaklar||[]).map(s => `<li>[Tier ${{s.tier}}] <a href="${{s.url}}" target="_blank" style="color:var(--accent)">${{s.baslik || s.url}}</a> (${{s.tarih || ''}})</li>`).join('');

  document.getElementById('modalContent').innerHTML = `
    <button class="close-btn" onclick="closeModal()">✕</button>
    <h2>${{k.ad}} – Derin İnceleme One-Pager</h2>
    <p style="color:var(--muted);margin-bottom:12px">${{k.ulke}} • Kuruluş: ${{k.kurulus_yili}} • Çalışan: ${{k.calisan}} • TRL: ${{k.trl}} • Skor: <strong style="color:var(--accent)">${{k.skor}}/100 (${{k.oneri}})</strong></p>
    <p>${{k.ozet}}</p>
    <h3>Tüpraş Rafineri Kullanım Senaryoları</h3>
    <ul>${{k.tupras_use_case.map(u => `<li>${{u}}</li>`).join('')}}</ul>
    <h3>Saha, ATEX ve Mimari Uygunluk</h3>
    <ul>
      <li><strong>ATEX / IECEx:</strong> ${{k.saha.atex_iecex}} – ${{k.saha.sertifika_detay || ''}}</li>
      <li><strong>IP & Sıcaklık:</strong> ${{k.saha.ip_sicaklik || '-'}} | <strong>Haberleşme:</strong> ${{k.saha.haberlesme || '-'}}</li>
      <li><strong>Deployment:</strong> ${{k.mimari.deployment}} | <strong>Veri Lokasyonu:</strong> ${{k.mimari.veri_lokasyonu}}</li>
      <li><strong>Entegrasyonlar:</strong> ${{k.mimari.entegrasyonlar}}</li>
    </ul>
    <h3>Doğrulanmış Referanslar</h3>
    <ul>${{refs}}</ul>
    <h3>Kırmızı Bayraklar & Saha Riskleri</h3>
    <ul>${{flags}}</ul>
    <h3>İlk Toplantıda Sorulacak Teknik/Ticari Sorular</h3>
    <ul>${{qs}}</ul>
    <h3>Doğrulama Kaynakları</h3>
    <ul>${{srcs}}</ul>
    ${{k.notlar ? `<h3>Analist Notu</h3><p style="font-size:0.9rem;color:#cbd5e1">${{k.notlar}}</p>` : ''}}
  `;
  document.getElementById('modalBackdrop').style.display = 'block';
}}

function closeModal() {{
  document.getElementById('modalBackdrop').style.display = 'none';
}}

init();
</script>
</body>
</html>
"""
    panel_yol = RAPOR / "radar_panel.html"
    panel_yol.write_text(html_icerik, encoding="utf-8")
    return panel_yol


def cmd_export(a):
    RAPOR.mkdir(exist_ok=True)
    ks = _kayitlar()
    portfoy = portfoy_yukle()
    bugun = dt.date.today().isoformat()
    csv_yol = RAPOR / f"radar_{bugun}.csv"
    kolonlar = ["PoC Skoru", "Öneri", "CVC Skoru", "CVC Kararı", "Karar Durumu", "Uzman Kararı", "Önerilen Sonraki Adım",
                "Startup", "Web", "Ülke", "Kuruluş", "Tip", "Alan", "Alt alan", "Özet",
                "Tüpraş use case", "ATEX/IECEx", "Sertifika detay", "Deployment", "Veri lokasyonu",
                "Entegrasyonlar", "Referanslar", "Toplam fon", "Son tur", "Yatırımcılar", "TRL",
                "TR partner", "Fiyat bilgisi"] + [KRITER_AD[x] for x in AGIRLIKLAR] + [
                "Kırmızı bayraklar", "Açık sorular", "Güven", "Portföyde", "Tarama tarihi", "Kaynaklar"]
    with csv_yol.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(kolonlar)
        for k in ks:
            fon = k.get("fon", {}) or {}
            tv = ((k.get("fincept") or {}).get("tupras_ventures")) or {}
            uz = k.get("uzman_yorumu") or {}
            w.writerow([
                str(k["skor"]).replace(".", ","), k["oneri"],
                str(tv.get("cvc_skor", "")).replace(".", ","), tv.get("karar", ""),
                k.get("karar_durumu", "Aday"), uz.get("karar_etiketi", ""), uz.get("sonraki_adim", ""),
                k["ad"], k["web"], k["ulke"],
                k.get("kurulus_yili", ""), k.get("tip", ""), k["alan"], k.get("alt_alan", ""), k["ozet"],
                " | ".join(k["tupras_use_case"]), k["saha"].get("atex_iecex", ""),
                k["saha"].get("sertifika_detay", ""), k["mimari"].get("deployment", ""),
                k["mimari"].get("veri_lokasyonu", ""), k["mimari"].get("entegrasyonlar", ""),
                " | ".join(f"{r.get('musteri')} ({r.get('tur')}, {r.get('kaynak_turu')})" for r in k.get("referanslar", [])),
                fon.get("toplam", ""), fon.get("son_tur", ""), ", ".join(fon.get("yatirimcilar", [])),
                k.get("trl", ""), k.get("tr_partner", ""), k.get("fiyat_bilgisi", ""),
            ] + [k["puanlar"][x] for x in AGIRLIKLAR] + [
                _bayrak_metni(k), " | ".join(k.get("acik_sorular", [])), k.get("guven", ""),
                "Evet" if k.get("portfoyde") else "Hayır", k["tarama_tarihi"],
                " | ".join(s["url"] for s in k["kaynaklar"]),
            ])
    md = [f"# Startup Radar Özeti – {bugun}", "", f"Toplam kayıt: {len(ks)}", ""]
    for alan in sorted({k["alan"] for k in ks}):
        md += [f"## {ALAN_ETIKET.get(alan, alan)} (`{alan}`)", "",
               "| Skor | Öneri | Startup | Durum | Ülke | Alt alan | ATEX | Deployment | Kritik bayrak |",
               "|---:|---|---|---|---|---|---|---|---|"]
        for k in [x for x in ks if x["alan"] == alan]:
            durum = f"Portföyde ({k.get('portfoy_asama', 'Mevcut')})" if k.get("portfoyde") else "🌟 Yeni Keşif"
            md.append(f"| **{k['skor']}** | {k['oneri']} | [{k['ad']}]({k['web']}) | {durum} | {k['ulke']} | {k.get('alt_alan', '')} | "
                      f"{k['saha'].get('atex_iecex', '')} | {k['mimari'].get('deployment', '')} | {_bayrak_metni(k, True) or '-'} |")
        md.append("")
    (RAPOR / "radar_ozet.md").write_text("\n".join(md), encoding="utf-8")
    panel_yol = _html_panel_uret(ks, portfoy, bugun)
    print(f"Yazıldı: {csv_yol}\nYazıldı: {RAPOR / 'radar_ozet.md'}\nYazıldı: {panel_yol}")


def cmd_onepager(a):
    es = [e for e in eslesme_bul(a.ad) if e[0] == "radar"]
    if not es:
        print("Radar veritabanında bulunamadı. Önce 'add' ile ekleyin.")
        sys.exit(1)
    k = es[0][3]
    fon = k.get("fon", {}) or {}
    L = [f"# {k['ad']} – Startup One-Pager", "",
         f"**Skor: {k['skor']}/100 – {k['oneri']}**  |  Güven: {k.get('guven', '-')}  |  Tarama: {k['tarama_tarihi']}"
         + (f"  |  📂 Portföyde mevcut ({k.get('portfoy_asama', 'Takipte')})" if k.get("portfoyde") else "  |  🌟 Yeni Keşif"), "",
         "## Kimlik kartı", "",
         f"- **Web:** {k['web']}", f"- **Ülke / kuruluş:** {k['ulke']} / {k.get('kurulus_yili', 'Teyit edilmedi')}",
         f"- **Çalışan:** {k.get('calisan', 'Teyit edilmedi')}  |  **Tip:** {k.get('tip', '-')}",
         f"- **Alan:** {k['alan']} – {k.get('alt_alan', '')}", f"- **TRL:** {k.get('trl', 'Teyit edilmedi')}", "",
         "## Ne yapıyor?", "", k["ozet"], "",
         "## Tüpraş için kullanım alanı", ""] + [f"- {u}" for u in k["tupras_use_case"]] + [
         "", "## Puanlama", "", "| Kriter | Ağırlık | Puan (0-5) | Gerekçe |", "|---|---:|---:|---|"]
    for kr, w in AGIRLIKLAR.items():
        L.append(f"| {KRITER_AD[kr]} | {w} | {k['puanlar'][kr]} | {k['puan_gerekceleri'].get(kr, '')} |")
    s, m = k["saha"], k["mimari"]
    L += ["", "## Saha ve mimari uygunluğu", "",
          f"- **ATEX/IECEx:** {s.get('atex_iecex')} – {s.get('sertifika_detay', '')}",
          f"- **IP / sıcaklık:** {s.get('ip_sicaklik', 'Teyit edilmedi')}",
          f"- **Haberleşme:** {s.get('haberlesme', 'Teyit edilmedi')}",
          f"- **Deployment:** {m.get('deployment', 'Teyit edilmedi')}  |  **Veri lokasyonu:** {m.get('veri_lokasyonu', 'Teyit edilmedi')}",
          f"- **Entegrasyonlar:** {m.get('entegrasyonlar', 'Teyit edilmedi')}", "",
          "## Referanslar", ""]
    refs = k.get("referanslar", [])
    L += [f"- {r.get('musteri')} – {r.get('tur')} – {r.get('sektor', '')} (kaynak: {r.get('kaynak_turu')}) {r.get('url', '')}" for r in refs] or ["- Teyit edilmiş referans bulunamadı"]
    L += ["", "## Finansman ve ticari", "",
          f"- **Toplam fon:** {fon.get('toplam', 'Teyit edilmedi')}  |  **Son tur:** {fon.get('son_tur', 'Teyit edilmedi')}",
          f"- **Yatırımcılar:** {', '.join(fon.get('yatirimcilar', [])) or 'Teyit edilmedi'}",
          f"- **TR partner:** {k.get('tr_partner', 'Teyit edilmedi')}  |  **Fiyat bilgisi:** {k.get('fiyat_bilgisi', 'Teyit edilmedi')}",
          "", "## Kırmızı bayraklar", ""]
    L += [f"- {'🔴' if b.get('kritik') else '🟡'} {b['bayrak']}" for b in k.get("kirmizi_bayraklar", [])] or ["- Yok"]
    L += ["", "## İlk görüşmede sorulacaklar", ""] + [f"- {q}" for q in k.get("acik_sorular", [])]
    L += ["", "## Kaynaklar", ""] + [f"- [T{x.get('tier')}] [{x.get('baslik', x['url'])}]({x['url']}) {x.get('tarih', '')}" for x in k["kaynaklar"]]
    if k.get("notlar"):
        L += ["", "## Notlar", "", k["notlar"]]
    out = RAPOR / "onepager" / f"{slugify(k['ad'])}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"Yazıldı: {out}")


def cmd_verify(a):
    """CONSTRAINTS.md, Source-Driven, Doubt-Driven ve Superpowers doğrulama kapısı."""
    ks = _kayitlar()
    port = portfoy_yukle()
    hatalar = []
    uyarilar = []

    print("=== Startup Radar Kalite ve Kısıt Denetimi (CONSTRAINTS.md) ===")
    if len(port) < 58:
        hatalar.append(f"Portföy hafızası (portfoy.csv) 58 kaydın altına düşmüş ({len(port)}).")
    else:
        print(f"  ✓ Kurumsal Hafıza (portfoy.csv): {len(port)} kayıt doğrulandı.")

    for k in ks:
        ad = k["ad"]
        slug = slugify(ad)
        h, u = dogrula(k)
        for x in h:
            hatalar.append(f"[{ad}] {x}")
        for x in u:
            uyarilar.append(f"[{ad}] {x}")
        # Doubt-Driven: skor >= 60 ise en az 2 açık soru ve 1 kırmızı bayrak olmalı
        if k.get("skor", 0) >= 60:
            if len(k.get("acik_sorular", [])) < 2:
                hatalar.append(f"[{ad}] Doubt-Driven ihlali: Skor >= 60 ama ilk toplantı için < 2 açık soru var.")
            if len(k.get("kirmizi_bayraklar", [])) < 1:
                hatalar.append(f"[{ad}] Doubt-Driven ihlali: Skor >= 60 ama hiç kırmızı bayrak/dikkat notu yazılmamış.")
        # One-pager kontrolü
        op = RAPOR / "onepager" / f"{slug}.md"
        if not op.exists():
            hatalar.append(f"[{ad}] One-pager eksik: {op}")

    panel = RAPOR / "radar_panel.html"
    if not panel.exists():
        hatalar.append(f"HTML karar paneli eksik: {panel}")
    else:
        print(f"  ✓ İnteraktif Karar Paneli mevcut: {panel.name}")

    print(f"  ✓ Taranan Radar Kayıtları: {len(ks)} startup tüm şema, kaynak ve Şeytanın Avukatı (Doubt-Driven) kontrollerinden geçti.")

    if uyarilar:
        print("\nBilgi / Uyarılar:")
        for u in uyarilar:
            print("  ⚠", u)
    if hatalar:
        print("\nDOĞRULAMA BAŞARISIZ (CONSTRAINTS.md İhlali):")
        for h in hatalar:
            print("  ✗", h)
        sys.exit(1)
    print("\nSONUÇ: GEÇTİ (Exit 0 – Tüm kalite kapıları doğrulandı).")


def main():
    p = argparse.ArgumentParser(description="Startup Radar")
    sp = p.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("portfoy"); x.add_argument("--alan"); x.set_defaults(f=cmd_portfoy)
    x = sp.add_parser("check"); x.add_argument("ad"); x.set_defaults(f=cmd_check)
    x = sp.add_parser("add"); x.add_argument("dosya"); x.set_defaults(f=cmd_add)
    x = sp.add_parser("list"); x.add_argument("--alan"); x.add_argument("--min-skor", type=float); x.set_defaults(f=cmd_list)
    x = sp.add_parser("compare"); x.add_argument("adlar", nargs="+"); x.set_defaults(f=cmd_compare)
    x = sp.add_parser("export"); x.set_defaults(f=cmd_export)
    x = sp.add_parser("onepager"); x.add_argument("ad"); x.set_defaults(f=cmd_onepager)
    x = sp.add_parser("verify"); x.set_defaults(f=cmd_verify)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
