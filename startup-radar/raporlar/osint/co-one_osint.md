# co-one (`co-one.co`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **65/100 – Orta Risk (Ek Belge Gerekir)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 co-one<br/>(-)"] -->|OWNS_DOMAIN| DOM["🌐 co-one.co"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 216.239.34.21, 216.239.36.21, 216.239.38.21"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Google Trust Services"]
    DOM -->|HAS_SUBDOMAIN| SUB0["co-one.co"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `RDAP kısıtlı (Ülke TLD)` • Bitiş: `-` • Registrar: `-` |
| `domain_to_ip` (DNS Çözümleme) | `216.239.34.21, 216.239.36.21, 216.239.38.21` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Google Trust Services` • Bitiş: `Jan  8 21:15:40 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Google Frontend` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `co-one.co` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Google Trust Services).
- Ülke TLD'si (.ch, .nl, .global vb.) gizlilik korumalı RDAP kullanıyor; resmi sicil numarası sözleşme öncesi teyit edilmeli.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
