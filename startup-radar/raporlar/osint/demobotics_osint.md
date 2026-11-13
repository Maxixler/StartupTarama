# DemoBotics (`example.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 DemoBotics<br/>(-)"] -->|OWNS_DOMAIN| DOM["🌐 example.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 172.66.147.243, 104.20.23.154"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 SSL Corporation"]
    DOM -->|HAS_SUBDOMAIN| SUB0["*.example.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["example.com"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `1995-08-14` • Bitiş: `2027-08-13` • Registrar: `RESERVED-Internet Assigned Numbers Authority` |
| `domain_to_ip` (DNS Çözümleme) | `172.66.147.243, 104.20.23.154` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `SSL Corporation` • Bitiş: `Dec 25 22:56:35 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `*.example.com`, `example.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (SSL Corporation).
- Domain köklü (1995-08-14 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
