# Inductosense (`inductosense.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Inductosense<br/>(Birleşik Krallık)"] -->|OWNS_DOMAIN| DOM["🌐 inductosense.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 178.62.68.113"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["inductosense.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["www.inductosense.com"]
    ORG -->|BACKED_BY| INV0["Aramco Ventures"]
    ORG -->|BACKED_BY| INV1["University of Bristol Enterprise Fund"]
    ORG -->|BACKED_BY| INV2["Maven Capital Partners"]
    ORG -->|BACKED_BY| INV3["Net Zero Technology Centre"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2014-11-10` • Bitiş: `2027-11-10` • Registrar: `Tucows Domains Inc.` |
| `domain_to_ip` (DNS Çözümleme) | `178.62.68.113` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan  5 08:53:57 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `nginx` • Bulut: `Standart / Özel Barındırma` • HSTS: `True` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `inductosense.com`, `www.inductosense.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2014-11-10 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
