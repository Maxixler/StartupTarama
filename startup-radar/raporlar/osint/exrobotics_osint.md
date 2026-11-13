# ExRobotics (`exrobotics.global`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-13

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 ExRobotics<br/>(Hollanda)"] -->|OWNS_DOMAIN| DOM["🌐 exrobotics.global"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 99.83.190.102, 75.2.70.75"]
    DOM -->|HOSTED_ON| CLD["☁️ Cloudflare CDN/WAF"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB1["m.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB2["mail.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB3["vpn.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB4["webmail.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB5["www.a.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB6["www.es.exrobotics.global"]
    DOM -->|HAS_SUBDOMAIN| SUB7["www.exrobotics.global"]
    ORG -->|BACKED_BY| INV0["FORWARD.one"]
    ORG -->|BACKED_BY| INV1["Rotterdam Port Fund"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2017-04-12` • Bitiş: `2027-04-12` • Registrar: `Hosting Concepts B.V. d/b/a Registrar.eu` |
| `domain_to_ip` (DNS Çözümleme) | `99.83.190.102, 75.2.70.75` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Dec 15 23:13:05 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `Gizli/CDN` • Bulut: `Cloudflare CDN/WAF` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `exrobotics.global`, `m.exrobotics.global`, `mail.exrobotics.global`, `vpn.exrobotics.global`, `webmail.exrobotics.global`, `www.a.exrobotics.global`, `www.es.exrobotics.global`, `www.exrobotics.global` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- Domain köklü (2017-04-12 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
