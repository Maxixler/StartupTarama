# Claroty (`claroty.com`) – Flowsint OSINT & KoçDiligence Varlık Grafiği

**KoçDiligence & BT Port Ön-Kontrol Skoru:** **100/100 – Düşük Risk (KoçDiligence & BT Port Uyumlu)**  |  Tarih: 2026-11-13

## 1. Flowsint Varlık İlişki Ağı (Entity Graph)

```mermaid
flowchart LR
    ORG["🏢 Claroty<br/>(ABD / İsrail)"] -->|OWNS_DOMAIN| DOM["🌐 claroty.com"]
    DOM -->|RESOLVES_TO| IP["🖧 IP: 151.101.3.52"]
    DOM -->|HOSTED_ON| CLD["☁️ Standart / Özel Barındırma"]
    DOM -->|ISSUED_SSL| SSL["🔒 Certainly"]
    DOM -->|HAS_SUBDOMAIN| SUB0["*.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB1["alive-guinea.pwbhlxq1.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB2["ample-macaw.wuhaiuto.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB3["assuring-bluejay.guup1qxi.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB4["aware-stud.tk75hqnm.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB5["becoming-dane.engu0tdw.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB6["boss-turkey.lrkmbikm.poc.claroty.com"]
    DOM -->|HAS_SUBDOMAIN| SUB7["capital-baboon.m7yfmugn.poc.claroty.com"]
    ORG -->|BACKED_BY| INV0["Golub Growth"]
    ORG -->|BACKED_BY| INV1["Delta-v Capital"]
    ORG -->|BACKED_BY| INV2["Temasek"]
    ORG -->|BACKED_BY| INV3["SoftBank Vision Fund 2"]
```

## 2. Pasif Enricher Çıktıları

| Enricher Modülü | Bulgu / Değer |
|---|---|
| `domain_to_rdap` (Kayıt & Tarih) | Kuruluş: `2015-03-02` • Bitiş: `2027-03-02` • Registrar: `GoDaddy.com, LLC` |
| `domain_to_ip` (DNS Çözümleme) | `151.101.3.52` |
| `domain_to_ssl` (TLS Sertifikası) | Geçerli: `True` • Sağlayıcı: `Certainly` • Bitiş: `Dec 11 17:48:39 2026 GMT` |
| `website_to_tech` (Sunucu & Bulut) | Sunucu: `nginx` • Bulut: `Standart / Özel Barındırma` • HSTS: `True` • CSP: `True` |
| `domain_to_subdomains` (`crt.sh`) | `*.claroty.com`, `alive-guinea.pwbhlxq1.poc.claroty.com`, `ample-macaw.wuhaiuto.poc.claroty.com`, `assuring-bluejay.guup1qxi.poc.claroty.com`, `aware-stud.tk75hqnm.poc.claroty.com`, `becoming-dane.engu0tdw.poc.claroty.com`, `boss-turkey.lrkmbikm.poc.claroty.com`, `capital-baboon.m7yfmugn.poc.claroty.com` |

## 3. KoçDiligence & Tüpraş BT Port Bulguları

### ✅ Doğrulanan Güçlü Yönler
- Geçerli kurumsal TLS/SSL sertifikası (Certainly).
- HSTS (Strict-Transport-Security) aktif.
- CSP / X-Frame-Options güvenlik başlıkları tanımlı.
- Domain köklü (2015-03-02 tarihinden beri kayıtlı) – KoçDiligence tabela şirketi riski düşük.
- Aktif SaaS/API alt alan adları tespit edildi (capital-baboon.m7yfmugn.poc.claroty.com).

### ⚠️ Dikkat Edilecekler & Sözleşme/SRM Önlemleri
- Kritik bulgu yok
