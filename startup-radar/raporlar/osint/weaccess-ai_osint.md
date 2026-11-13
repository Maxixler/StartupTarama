# weaccess.ai (`weaccess.ai`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **75/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-14

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 weaccess.ai<br/>(-)"] -->|OWNS_DOMAIN| DOM["🌐 weaccess.ai"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 18.196.168.235"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Let's Encrypt"]
    DOM -->|HAS_SUBDOMAIN| SUB0["ais.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB1["aisv2.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB2["api.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB3["app.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB4["at.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB5["bt.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB6["cb.weaccess.ai"]
    DOM -->|HAS_SUBDOMAIN| SUB7["challange.weaccess.ai"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2022-12-06` • Bitiş: `2026-12-06` • Registrar: `Atak Domain Bilgi Teknolojileri A.Ş.` |
| `domain_to_ip` (DNS Çözümleme) | `18.196.168.235` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Let's Encrypt` • Bitiş: `Jan 26 22:29:47 2027 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `nginx` • Bulut: `Standart / Özel Barındırma` • HSTS: `False` • CSP: `False` |
| `domain_to_subdomains` (`crt.sh`) | `ais.weaccess.ai`, `aisv2.weaccess.ai`, `api.weaccess.ai`, `app.weaccess.ai`, `at.weaccess.ai`, `bt.weaccess.ai`, `cb.weaccess.ai`, `challange.weaccess.ai` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Let's Encrypt).
- Domain köklü (2022-12-06 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.
- Aktif SaaS/API alt alan adları tespit edildi (api.weaccess.ai, app.weaccess.ai, rpapi.weaccess.ai, testapi.weaccess.ai, testapp.weaccess.ai).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- HSTS başlığı eksik (orta seviye web güvenlik bulgusu).
