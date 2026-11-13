# materialimpact (`materialimpact.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 materialimpact<br/>(-)"] -->|OWNS_DOMAIN| DOM["🌐 materialimpact.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 35.232.42.216"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["materialimpact.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["www.materialimpact.com"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2007-02-03` • Bitiş: `2027-02-03` • Registrar: `Squarespace Domains II LLC` |
| `domain_to_ip` (DNS Çözümleme) | `35.232.42.216` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 10 03:48:52 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `nginx` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `materialimpact.com`, `www.materialimpact.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- Domain köklü (2007-02-03 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
