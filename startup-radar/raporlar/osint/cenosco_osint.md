# Cenosco (`cenosco.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Cenosco<br/>(Hollanda)"] -->|OWNS_DOMAIN| DOM["🌐 cenosco.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 37.139.0.9"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["cenosco.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["www.cenosco.com"]
    ORG -->|BACKED_BY| INV0["Summit Partners"]
    ORG -->|BACKED_BY| INV1["Fortino Capital"]
    ORG -->|BACKED_BY| INV2["Shell (teknoloji kökeni)"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2007-03-14` • Bitiş: `2027-03-14` • Registrar: `Tucows Domains Inc.` |
| `domain_to_ip` (DNS Çözümleme) | `37.139.0.9` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 31 13:51:46 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `LiteSpeed` • Bulut: `Standart / Özel Barındırma` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `cenosco.com`, `www.cenosco.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2007-03-14 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
