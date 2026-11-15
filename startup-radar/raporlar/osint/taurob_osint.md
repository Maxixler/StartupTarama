# Taurob (`taurob.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Taurob<br/>(Avusturya)"] -->|OWNS_DOMAIN| DOM["🌐 taurob.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 5.135.23.164"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["taurob.com"]
    ORG -->|BACKED_BY| INV0["TotalEnergies"]
    ORG -->|BACKED_BY| INV1["Equinor"]
    ORG -->|BACKED_BY| INV2["Net Zero Technology Centre (NZTC)"]
    ORG -->|BACKED_BY| INV3["FFG Austria"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2010-03-17` • Bitiş: `2027-03-17` • Registrar: `OVH sas` |
| `domain_to_ip` (DNS Çözümleme) | `5.135.23.164` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 10 04:59:57 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Apache` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `taurob.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- Domain köklü (2010-03-17 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
