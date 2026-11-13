# Gecko Robotics (`geckorobotics.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **90/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-13

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Gecko Robotics<br/>(ABD)"] -->|OWNS_DOMAIN| DOM["🌐 geckorobotics.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 216.150.16.193, 216.150.1.193"]
    DOM -->|HOSTED_ON| CLD["☁️ Vercel"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["access.cloud.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["aruco-marker-pose-provider.dev.internal.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB2["aruco-marker-pose-provider.internal.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB3["asset-fix.dev.cloud.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB4["assetfix-worker.cloud.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB5["assets.cloud.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB6["assets.dev.cloud.geckorobotics.com"]
    DOM -->|HAS_SUBDOMAIN| SUB7["binalyzer.dev.cloud.geckorobotics.com"]
    ORG -->|BACKED_BY| INV0["Cox Enterprises"]
    ORG -->|BACKED_BY| INV1["Founders Fund"]
    ORG -->|BACKED_BY| INV2["USIT"]
    ORG -->|BACKED_BY| INV3["Y Combinator"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2013-03-11` • Bitiş: `2027-03-11` • Registrar: `Cloudflare, Inc.` |
| `domain_to_ip` (DNS Çözümleme) | `216.150.16.193, 216.150.1.193` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan 10 13:53:12 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Vercel` • Bulut: `Vercel` • HSTS: `True` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `access.cloud.geckorobotics.com`, `aruco-marker-pose-provider.dev.internal.geckorobotics.com`, `aruco-marker-pose-provider.internal.geckorobotics.com`, `asset-fix.dev.cloud.geckorobotics.com`, `assetfix-worker.cloud.geckorobotics.com`, `assets.cloud.geckorobotics.com`, `assets.dev.cloud.geckorobotics.com`, `binalyzer.dev.cloud.geckorobotics.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- Domain köklü (2013-03-11 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.
- Aktif SaaS/API alt alan adları tespit edildi (access.cloud.geckorobotics.com, asset-fix.dev.cloud.geckorobotics.com, assetfix-worker.cloud.geckorobotics.com, assets.cloud.geckorobotics.com, assets.dev.cloud.geckorobotics.com).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Dış bulut/portal alt alan adları mevcut – Tüpraş PoC'sinde 'Data Upload Off' veya On-Prem kurulum şartı sözleşmeye eklenmeli.
