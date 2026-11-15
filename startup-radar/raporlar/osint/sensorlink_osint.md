# Sensorlink (`sensorlink.no`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **60/100 – Orta Risk (Ek Belge Gerekir)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Sensorlink<br/>(Norveç)"] -->|OWNS_DOMAIN| DOM["🌐 sensorlink.no"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 70.34.222.181"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["sensorlink.no"]
    DOM -->|HAS_SUBDOMAIN| SUB1["www.sensorlink.no"]
    ORG -->|BACKED_BY| INV0["Investinor"]
    ORG -->|BACKED_BY| INV1["Innovation Norway"]
    ORG -->|BACKED_BY| INV2["Equinor Technology R&D"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2025-03-28` • Bitiş: `Teyit edilmedi` • Registrar: `KLERI NORGE AS` |
| `domain_to_ip` (DNS Çözümleme) | `70.34.222.181` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan 29 00:35:46 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `nginx` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `sensorlink.no`, `www.sensorlink.no` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
- Domain yeni (2025-03-28) – KoçDiligence için resmi ticaret sicili belgesi (Companies House / ZEFIX) mutlaka istenmeli.
