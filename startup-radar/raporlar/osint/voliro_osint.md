# Voliro (`voliro.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Voliro<br/>(İsviçre)"] -->|OWNS_DOMAIN| DOM["🌐 voliro.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 151.101.2.159"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["analytics.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["api.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB2["auth.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB3["cdn.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB4["cloud.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB5["email.mailgun.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB6["help.voliro.com"]
    DOM -->|HAS_SUBDOMAIN| SUB7["mission.voliro.com"]
    ORG -->|BACKED_BY| INV0["Cherry Ventures"]
    ORG -->|BACKED_BY| INV1["noa (formerly A/O)"]
    ORG -->|BACKED_BY| INV2["UBS"]
    ORG -->|BACKED_BY| INV3["ETH Zurich Foundation"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2012-11-30` • Bitiş: `2027-11-30` • Registrar: `NameCheap, Inc.` |
| `domain_to_ip` (DNS Çözümleme) | `151.101.2.159` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 19 05:02:27 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Flywheel/5.1.0` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `analytics.voliro.com`, `api.voliro.com`, `auth.voliro.com`, `cdn.voliro.com`, `cloud.voliro.com`, `email.mailgun.voliro.com`, `help.voliro.com`, `mission.voliro.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- Domain köklü (2012-11-30 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.
- Aktif SaaS/API alt alan adları tespit edildi (api.voliro.com, cloud.voliro.com, mt-link.cloud.voliro.com).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
- Dış bulut/portal alt alan adları mevcut – Tüpraş PoC'sinde 'Data Upload Off' veya On-Prem kurulum şartı sözleşmeye eklenmeli.
