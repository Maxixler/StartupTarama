# Sorama (`sorama.eu`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **90/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Sorama<br/>(Hollanda)"] -->|OWNS_DOMAIN| DOM["🌐 sorama.eu"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 199.60.103.17, 199.60.103.117"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["94dd9120.sni.cloudflaressl.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["sorama.eu"]
    ORG -->|BACKED_BY| INV0["BOM Brabant Ventures"]
    ORG -->|BACKED_BY| INV1["TU Eindhoven Holding"]
    ORG -->|BACKED_BY| INV2["EU Horizon"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `RDAP kısıtlı (Ülke TLD)` • Bitiş: `-` • Registrar: `-` |
| `domain_to_ip` (DNS Çözümleme) | `199.60.103.17, 199.60.103.117` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Feb 11 20:15:17 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `94dd9120.sni.cloudflaressl.com`, `sorama.eu` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Ülke TLD'si (.ch, .nl, .global vb.) gizlilik korumalı RDAP kullanıyor; resmi sicil numarası sözleşme öncesi teyit edilmeli.
- Aktif SaaS/API alt alan adları tespit edildi (94dd9120.sni.cloudflaressl.com).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Dış bulut/portal alt alan adları mevcut – Tüpraş PoC'sinde 'Data Upload Off' veya On-Prem kurulum şartı sözleşmeye eklenmeli.
