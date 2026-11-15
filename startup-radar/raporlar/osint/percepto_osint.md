# Percepto (`percepto.co`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **90/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Percepto<br/>(ABD / İsrail)"] -->|OWNS_DOMAIN| DOM["🌐 percepto.co"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 172.66.41.18, 172.66.42.238"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["algo-tx2-httpserver.tele.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB1["base-1059-files.devices.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB2["base-2316-interface.tele.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB3["base-2384-interface.tele.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB4["base-advantech-2390-httpserver.devices.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB5["base-cop-ogi-2088-robot-server.tele.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB6["base-cop-ogi-2089-robot-server.tele.percepto.co"]
    DOM -->|HAS_SUBDOMAIN| SUB7["base-delek-big-springs-adv-2376-robot-server.tele.percepto.co"]
    ORG -->|BACKED_BY| INV0["Koch Disruptive Technologies"]
    ORG -->|BACKED_BY| INV1["Delek US Holdings"]
    ORG -->|BACKED_BY| INV2["US Venture Partners"]
    ORG -->|BACKED_BY| INV3["Spider Capital"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `RDAP kısıtlı (Ülke TLD)` • Bitiş: `-` • Registrar: `-` |
| `domain_to_ip` (DNS Çözümleme) | `172.66.41.18, 172.66.42.238` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 20 08:13:33 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `cloudflare` • Bulut: `Cloudflare CDN/WAF` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `algo-tx2-httpserver.tele.percepto.co`, `base-1059-files.devices.percepto.co`, `base-2316-interface.tele.percepto.co`, `base-2384-interface.tele.percepto.co`, `base-advantech-2390-httpserver.devices.percepto.co`, `base-cop-ogi-2088-robot-server.tele.percepto.co`, `base-cop-ogi-2089-robot-server.tele.percepto.co`, `base-delek-big-springs-adv-2376-robot-server.tele.percepto.co` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Ülke TLD'si (.ch, .nl, .global vb.) gizlilik korumalı RDAP kullanıyor; resmi sicil numarası sözleşme öncesi teyit edilmeli.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
