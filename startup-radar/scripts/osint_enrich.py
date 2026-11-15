#!/usr/bin/env python3
"""Flowsint OSINT & KoçDiligence / BT Port Varlık Grafiği (Entity Graph) Zenginleştirici.

Kaynak mimari: reconurge/flowsint (domain/to_ssl, domain/to_subdomains, domain/to_whois, website/to_technologies)
Yalnızca Python standart kütüphanesi (sıfır maliyet, sıfır API anahtarı).

Kullanım:
  python scripts/osint_enrich.py anybotics.com --ad "ANYbotics"
  python scripts/osint_enrich.py --all
"""
import argparse
import datetime as dt
import json
import re
import socket
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KOK = Path(__file__).resolve().parent.parent
DB = KOK / "data" / "radar.json"
OSINT_DIR = KOK / "data" / "osint"
RAPOR_OSINT = KOK / "raporlar" / "osint"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) StartupRadar-OSINT/1.0"


def slugify(s: str) -> str:
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    s = s.translate(tr).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def clean_domain(url_or_domain: str) -> str:
    s = url_or_domain.strip().lower()
    if "://" in s:
        s = urllib.parse.urlparse(s).netloc
    s = s.split("/")[0].split(":")[0]
    if s.startswith("www."):
        s = s[4:]
    return s


# ---------------------------------------------------------------- Flowsint Enrichers
def enrich_domain_to_ip(domain: str) -> dict:
    """[Socket DNS] domain_to_ip enricher."""
    try:
        hostname, aliases, ips = socket.gethostbyname_ex(domain)
        return {"hostname": hostname, "aliases": aliases, "ips": ips[:5]}
    except Exception as e:
        return {"hostname": domain, "aliases": [], "ips": [], "error": str(e)}


def enrich_domain_to_ssl(domain: str) -> dict:
    """[Live TLS] domain_to_ssl enricher."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((domain, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                issuer = dict(x[0] for x in cert.get("issuer", []))
                subject = dict(x[0] for x in cert.get("subject", []))
                sans = [v for k, v in cert.get("subjectAltName", []) if k == "DNS"]
                return {
                    "valid": True,
                    "issuer_org": issuer.get("organizationName", "Bilinmiyor"),
                    "issuer_cn": issuer.get("commonName", ""),
                    "subject_cn": subject.get("commonName", domain),
                    "not_before": cert.get("notBefore", ""),
                    "not_after": cert.get("notAfter", ""),
                    "sans": sorted(set(sans))[:20],
                }
    except Exception as e:
        return {"valid": False, "error": str(e), "sans": []}


def enrich_domain_to_rdap(domain: str) -> dict:
    """[RDAP Public Registry] domain_to_whois enricher."""
    url = f"https://rdap.org/domain/{domain}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rdap+json"})
        with urllib.request.urlopen(req, timeout=7) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            events = {e.get("eventAction"): e.get("eventDate", "")[:10] for e in data.get("events", [])}
            status = data.get("status", [])
            registrar = ""
            for ent in data.get("entities", []):
                if "registrar" in ent.get("roles", []):
                    vcard = ent.get("vcardArray", [None, []])[1]
                    for item in vcard:
                        if item[0] == "fn":
                            registrar = item[3]
            return {
                "found": True,
                "registration_date": events.get("registration", "Teyit edilmedi"),
                "expiration_date": events.get("expiration", "Teyit edilmedi"),
                "last_changed": events.get("last changed", ""),
                "registrar": registrar or "RDAP Kayıtlı",
                "status": status[:4],
            }
    except Exception as e:
        return {"found": False, "registration_date": "RDAP kısıtlı (Ülke TLD)", "registrar": "-", "error": str(e)}


def enrich_domain_to_subdomains(domain: str, fallback_sans: list) -> list:
    """[crt.sh Certificate Transparency] domain_to_subdomains enricher."""
    url = f"https://crt.sh/?q=%.{domain}&output=json"
    subs = set(fallback_sans)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=7) as resp:
            rows = json.loads(resp.read().decode("utf-8", errors="replace"))
            for r in rows[:150]:
                for name in (r.get("name_value") or "").splitlines():
                    name = name.strip().lower().lstrip("*.")
                    if name.endswith(domain) and name != domain:
                        subs.add(name)
    except Exception:
        pass
    return sorted(subs)[:25]


def _parse_headers(hdrs: dict, final_url: str) -> dict:
    server = hdrs.get("server", "Gizli/CDN")
    hsts = bool(hdrs.get("strict-transport-security"))
    csp = bool(hdrs.get("content-security-policy"))
    xfo = bool(hdrs.get("x-frame-options"))
    cf = "cloudflare" in server.lower() or "cf-ray" in hdrs
    aws = "amazons3" in server.lower() or "x-amz-cf-id" in hdrs or "awselb" in str(hdrs).lower()
    azure = "azure" in str(hdrs).lower() or "x-azure-ref" in hdrs
    gcp = "gws" in server.lower() or ("via" in hdrs and "google" in hdrs.get("via", "").lower())
    vercel = "vercel" in server.lower() or "x-vercel-id" in hdrs
    bulut = []
    if cf:
        bulut.append("Cloudflare CDN/WAF")
    if aws:
        bulut.append("AWS (Amazon CloudFront/ELB)")
    if azure:
        bulut.append("Microsoft Azure")
    if gcp:
        bulut.append("Google Cloud")
    if vercel:
        bulut.append("Vercel")
    return {
        "reachable": True,
        "final_url": final_url,
        "server": server,
        "hsts": hsts,
        "csp": csp,
        "xfo": xfo,
        "cloud_signals": bulut or ["Standart / Özel Barındırma"],
    }


def enrich_website_to_tech(domain: str) -> dict:
    """[HTTP Headers & Cloud Footprint] website_to_technologies enricher."""
    import urllib.error
    for proto in ("https", "http"):
        for prefix in ("www.", ""):
            url = f"{proto}://{prefix}{domain}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=7) as resp:
                    hdrs = {k.lower(): v for k, v in resp.headers.items()}
                    return _parse_headers(hdrs, resp.geturl())
            except urllib.error.HTTPError as e:
                if e.headers:
                    hdrs = {k.lower(): v for k, v in e.headers.items()}
                    return _parse_headers(hdrs, url)
            except Exception:
                continue
    return {"reachable": False, "server": "-", "hsts": False, "csp": False, "xfo": False, "cloud_signals": []}


def degerlendir_kocdiligence_bt(osint: dict, radar_kayit: dict = None) -> dict:
    """KoçDiligence ve Tüpraş BT Port / SRM siber güvenlik ön-kontrol değerlendirmesi."""
    puan = 0
    bulgular = []
    riskler = []

    if osint["ssl"].get("valid"):
        puan += 30
        bulgular.append(f"Geçerli kurumsal TLS/SSL sertifikası ({osint['ssl'].get('issuer_org')}).")
    else:
        riskler.append("SSL sertifikası doğrulanamadı – BT Port incelemesinde blokaj yaratabilir.")

    if osint["tech"].get("reachable"):
        puan += 20
        if osint["tech"].get("hsts"):
            puan += 15
            bulgular.append("HSTS (Strict-Transport-Security) aktif.")
        else:
            riskler.append("HSTS başlığı eksik (orta seviye web güvenlik bulgusu).")
        if osint["tech"].get("csp") or osint["tech"].get("xfo"):
            puan += 10
            bulgular.append("CSP / X-Frame-Options güvenlik başlıkları tanımlı.")

    reg = osint["rdap"].get("registration_date", "")
    if reg and reg[:4].isdigit():
        yil = int(reg[:4])
        if yil <= 2022:
            puan += 25
            bulgular.append(f"Domain köklü ({reg} tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.")
        else:
            puan += 10
            riskler.append(f"Domain yeni ({reg}) – KoçDiligence için resmi ticaret sicili belgesi (Companies House / ZEFIX) mutlaka istenmeli.")
    else:
        puan += 15
        bulgular.append("Ülke TLD'si (.ch, .nl, .global vb.) gizlilik korumalı RDAP kullanıyor; resmi sicil numarası sözleşme öncesi teyit edilmeli.")

    # Bulut / SaaS alt alan adı tespiti
    saas_subs = [s for s in osint["subdomains"] if any(k in s for k in ("cloud", "app", "portal", "api", " customer", "login"))]
    if saas_subs:
        bulgular.append(f"Aktif SaaS/API alt alan adları tespit edildi ({', '.join(saas_subs[:5])}).")
        if radar_kayit and radar_kayit.get("mimari", {}).get("deployment") != "on-prem":
            riskler.append("Dış bulut/portal alt alan adları mevcut – Tüpraş PoC'sinde 'Data Upload Off' veya On-Prem kurulum şartı sözleşmeye eklenmeli.")

    seviye = "Düşük Risk (KoçDiligence & BT Port Uyumlu)" if puan >= 70 else ("Orta Risk (Ek Belge Gerekir)" if puan >= 45 else "Yüksek Risk")
    return {"skor": min(100, puan), "seviye": seviye, "bulgular": bulgular, "riskler": riskler}


def rapor_uret(osint: dict, radar_kayit: dict = None) -> Path:
    RAPOR_OSINT.mkdir(parents=True, exist_ok=True)
    ad = osint["ad"]
    dom = osint["domain"]
    slug = slugify(ad)
    deg = osint["degerlendirme"]

    ips = ", ".join(osint["dns"].get("ips", [])[:3]) or "Çözümlenemedi"
    clouds = ", ".join(osint["tech"].get("cloud_signals", []))
    subs = osint["subdomains"][:8]
    sub_nodes = "\n".join(f'    DOM -->|HAS_SUBDOMAIN| SUB{i}["{s}"]' for i, s in enumerate(subs))

    yatirimcilar = []
    if radar_kayit:
        yatirimcilar = (radar_kayit.get("fon") or {}).get("yatirimcilar", [])[:4]
    inv_nodes = "\n".join(f'    ORG -->|BACKED_BY| INV{i}["{y}"]' for i, y in enumerate(yatirimcilar))

    md = [
        f"# {ad} (`{dom}`) – Flowsint OSINT & KoçDiligence Varlık Grafiği",
        "",
        f"**KoçDiligence & BT Port Ön-Kontrol Skoru:** **{deg['skor']}/100 – {deg['seviye']}**  |  Tarih: {osint['tarih']}",
        "",
        "## 1. Flowsint Varlık İlişki Ağı (Entity Graph)",
        "",
        "```mermaid",
        "flowchart LR",
        f'    ORG["🏢 {ad}<br/>({osint.get("ulke", "Kurumsal Varlık")})"] -->|OWNS_DOMAIN| DOM["🌐 {dom}"]',
        f'    DOM -->|RESOLVES_TO| IP["🖧 IP: {ips}"]',
        f'    DOM -->|HOSTED_ON| CLD["☁️ {clouds}"]',
        f'    DOM -->|ISSUED_SSL| SSL["🔒 {osint["ssl"].get("issuer_org", "TLS")}"]',
    ]
    if sub_nodes:
        md.append(sub_nodes)
    if inv_nodes:
        md.append(inv_nodes)
    md += [
        "```",
        "",
        "## 2. Pasif Enricher Çıktıları",
        "",
        "| Enricher Modülü | Bulgu / Değer |",
        "|---|---|",
        f"| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `{osint['rdap'].get('registration_date', '-')}` • Bitiş: `{osint['rdap'].get('expiration_date', '-')}` • Registrar: `{osint['rdap'].get('registrar', '-')}` |",
        f"| `domain_to_ip` (DNS Çözümleme) | `{ips}` |",
        f"| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `{osint['ssl'].get('valid')}` • Sağlayıcı: `{osint['ssl'].get('issuer_org', '-')}` • Bitiş: `{osint['ssl'].get('not_after', '-')}` |",
        f"| `website_to_tech` (Sunucu & Bulut) | Sunucu: `{osint['tech'].get('server', '-')}` • Bulut: `{clouds}` • HSTS: `{osint['tech'].get('hsts')}` • CSP: `{osint['tech'].get('csp')}` |",
        f"| `domain_to_subdomains` (`crt.sh`) | {', '.join(f'`{s}`' for s in subs) or 'Yok'} |",
        "",
        "## 3. KoçDiligence & Tüpraş BT Port Bulguları",
        "",
        "### ✅ Doğrulanan Güçlü Yönler",
    ]
    md += [f"- {b}" for b in deg["bulgular"]] or ["- Yok"]
    md += ["", "### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri"]
    md += [f"- {r}" for r in deg["riskler"]] or ["- Kritik bulgu yok"]

    out = RAPOR_OSINT / f"{slug}_osint.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    return out


def calistir_tek(domain: str, ad: str, radar_kayit: dict = None, kaydet: bool = True):
    dom = clean_domain(domain)
    print(f"[Flowsint OSINT] Taranıyor: {ad} ({dom}) ...")
    dns = enrich_domain_to_ip(dom)
    ssl_info = enrich_domain_to_ssl(dom)
    rdap = enrich_domain_to_rdap(dom)
    subs = enrich_domain_to_subdomains(dom, ssl_info.get("sans", []))
    tech = enrich_website_to_tech(dom)

    osint = {
        "ad": ad,
        "domain": dom,
        "ulke": (radar_kayit or {}).get("ulke", "-"),
        "tarih": dt.date.today().isoformat(),
        "dns": dns,
        "ssl": ssl_info,
        "rdap": rdap,
        "subdomains": subs,
        "tech": tech,
    }
    osint["degerlendirme"] = degerlendir_kocdiligence_bt(osint, radar_kayit)

    if kaydet:
        OSINT_DIR.mkdir(parents=True, exist_ok=True)
        slug = slugify(ad)
        (OSINT_DIR / f"{slug}.json").write_text(json.dumps(osint, ensure_ascii=False, indent=2), encoding="utf-8")
        rapor_yol = rapor_uret(osint, radar_kayit)
        print(f"  ✓ Skor: {osint['degerlendirme']['skor']}/100 ({osint['degerlendirme']['seviye']}) → {rapor_yol}")
    return osint


def main():
    p = argparse.ArgumentParser(description="Flowsint OSINT & KoçDiligence Enricher")
    p.add_argument("domain", nargs="?", help="Hedef domain (örn. anybotics.com)")
    p.add_argument("--ad", help="Şirket adı")
    p.add_argument("--all", action="store_true", help="Radar veritabanındaki tüm şirketleri zenginleştir")
    a = p.parse_args()

    db = json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {"kayitlar": {}}

    if a.all:
        for slug, k in db["kayitlar"].items():
            calistir_tek(k["web"], k["ad"], k)
    elif a.domain:
        ad = a.ad or a.domain
        kayit = db["kayitlar"].get(slugify(ad))
        calistir_tek(a.domain, ad, kayit)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
