# QLM Technology (`qlmtec.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 QLM Technology<br/>(Birleşik Krallık)"] -->|OWNS_DOMAIN| DOM["🌐 qlmtec.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 44.245.86.112"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["qlmtec.com"]
    ORG -->|BACKED_BY| INV0["SLB (Schlumberger)"]
    ORG -->|BACKED_BY| INV1["Green Angel Ventures"]
    ORG -->|BACKED_BY| INV2["Enterprise100"]
    ORG -->|BACKED_BY| INV3["Innovate UK"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2016-12-11` • Bitiş: `2031-12-11` • Registrar: `GoDaddy.com, LLC` |
| `domain_to_ip` (DNS Çözümleme) | `44.245.86.112` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan  9 23:43:27 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Caddy` • Bulut: `Standart / Özel Barındırma` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `qlmtec.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2016-12-11 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
