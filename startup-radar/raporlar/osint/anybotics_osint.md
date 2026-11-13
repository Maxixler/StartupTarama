# ANYbotics (`anybotics.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-13

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 ANYbotics<br/>(İsviçre)"] -->|OWNS_DOMAIN| DOM["🌐 anybotics.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 162.159.135.42"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Google Trust Services"]
    DOM -->|HAS_SUBDOMAIN| SUB0["*.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["1.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB2["anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB3["anymal-chat-bot.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB4["api-raas-accenture.prod.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB5["api-raas-anybotics-commissioning.prod.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB6["api-raas-anybotics.prod.anybotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB7["api-raas-cognite.prod.anybotics.com"]
    ORG -->|BACKED_BY| INV0["Aramco Ventures"]
    ORG -->|BACKED_BY| INV1["Walden Catalyst"]
    ORG -->|BACKED_BY| INV2["NGP Capital"]
    ORG -->|BACKED_BY| INV3["Bessemer Venture Partners"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2013-09-12` • Bitiş: `2027-09-12` • Registrar: `Ascio Technologies, Inc. Danmark - Filial af Ascio technologies, Inc. USA` |
| `domain_to_ip` (DNS Çözümleme) | `162.159.135.42` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Google Trust Services` • Bitiş: `Feb  1 03:10:22 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `*.anybotics.com`, `1.anybotics.com`, `anybotics.com`, `anymal-chat-bot.anybotics.com`, `api-raas-accenture.prod.anybotics.com`, `api-raas-anybotics-commissioning.prod.anybotics.com`, `api-raas-anybotics.prod.anybotics.com`, `api-raas-cognite.prod.anybotics.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Google Trust Services).
- Domain köklü (2013-09-12 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.
- Aktif SaaS/API alt alan adları tespit edildi (api-raas-accenture.prod.anybotics.com, api-raas-anybotics-commissioning.prod.anybotics.com, api-raas-anybotics.prod.anybotics.com, api-raas-cognite.prod.anybotics.com, api-raas-cpc.prod.anybotics.com).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
- Dış bulut/portal alt alan adları mevcut – Tüpraş PoC'sinde 'Data Upload Off' veya On-Prem kurulum şartı sözleşmeye eklenmeli.
