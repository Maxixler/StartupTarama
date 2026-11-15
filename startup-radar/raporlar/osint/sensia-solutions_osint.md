# Sensia Solutions (`sensia-solutions.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Sensia Solutions<br/>(İspanya)"] -->|OWNS_DOMAIN| DOM["🌐 sensia-solutions.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 104.26.13.122, 104.26.12.122, 172.67.72.62"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Google Trust Services"]
    DOM -->|HAS_SUBDOMAIN| SUB0["*.sensia-solutions.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["sensia-solutions.com"]
    ORG -->|BACKED_BY| INV0["European Innovation Council (EIC)"]
    ORG -->|BACKED_BY| INV1["UC3M"]
    ORG -->|BACKED_BY| INV2["CDTI Spain"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2009-05-04` • Bitiş: `2027-05-04` • Registrar: `IONOS SE` |
| `domain_to_ip` (DNS Çözümleme) | `104.26.13.122, 104.26.12.122, 172.67.72.62` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Google Trust Services` • Bitiş: `Jan 20 16:02:09 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `*.sensia-solutions.com`, `sensia-solutions.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Google Trust Services).
- Domain köklü (2009-05-04 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
