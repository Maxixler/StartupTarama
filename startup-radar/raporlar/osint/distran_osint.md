# Distran (`distran.swiss`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Distran<br/>(İsviçre)"] -->|OWNS_DOMAIN| DOM["🌐 distran.swiss"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 216.150.1.1"]
    DOM -->|HOSTED_ON| CLD["☁️ Vercel"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["distran.swiss"]
    ORG -->|BACKED_BY| INV0["Innosuisse"]
    ORG -->|BACKED_BY| INV1["Venture Kick"]
    ORG -->|BACKED_BY| INV2["ETH Zurich Spin-off Ekosistemi"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2019-05-16` • Bitiş: `2027-05-16` • Registrar: `OVH` |
| `domain_to_ip` (DNS Çözümleme) | `216.150.1.1` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan  8 01:55:11 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Vercel` • Bulut: `Vercel` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `distran.swiss` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2019-05-16 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
