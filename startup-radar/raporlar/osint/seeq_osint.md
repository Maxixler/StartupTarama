# Seeq (`seeq.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Seeq<br/>(ABD)"] -->|OWNS_DOMAIN| DOM["🌐 seeq.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 104.18.24.101, 104.18.25.101"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["seeq.com"]
    ORG -->|BACKED_BY| INV0["Aramco Ventures"]
    ORG -->|BACKED_BY| INV1["Chevron Technology Ventures"]
    ORG -->|BACKED_BY| INV2["Sixth Street"]
    ORG -->|BACKED_BY| INV3["Altira Group"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2003-12-12` • Bitiş: `2027-12-12` • Registrar: `NameCheap, Inc.` |
| `domain_to_ip` (DNS Çözümleme) | `104.18.24.101, 104.18.25.101` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 16 15:04:18 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `seeq.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2003-12-12 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
