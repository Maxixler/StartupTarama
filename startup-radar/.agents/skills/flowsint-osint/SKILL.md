---
name: flowsint-osint
description: >-
  Flowsint (reconurge/flowsint) ve ECC (osint-investigation) tabanlı pasif OSINT,
  varlık ilişki ağı (Entity Graph: Şirket -> Domain -> SSL/Subdomain -> Bulut/Sunucu ->
  Ticaret Sicili -> Yatırımcı) ve KoçDiligence / BT Port siber güvenlik ön-kontrol
  yeteneği. Bir startup'ın kurumsal kimliğini, domain/altyapı geçmişini, bulut
  lokasyonunu ve tedarikçi riskini doğrulamak için kullanılır.
metadata:
  origin: reconurge/flowsint + affaan-m/ECC (osint-investigation)
---

# Flowsint OSINT & KoçDiligence Varlık Grafiği (Entity Graph) Yeteneği

Bu yetenek, [`reconurge/flowsint`](https://github.com/reconurge/flowsint) projesinin **Enricher (Zenginleştirici) ve Varlık Grafiği (Entity Graph)** mimarisi ile [`affaan-m/ECC`](https://github.com/affaan-m/everything-claude-code) içindeki **`osint-investigation`** metodolojisini Tüpraş Açık İnovasyon süreçlerine uyarlar.

## Neden Kullanılır? (Tüpraş Saha Gerçeği)
Tüpraş PoC süreçlerinde iki kritik kurumsal engel öne çıkmaktadır:
1. **KoçDiligence Onboarding Engeli:** *Archimetis* ve *Nexterity* örneklerinde olduğu gibi; ortaklık yapısı şeffaf olmayan, ticaret sicili/adresi ile domain sahibi uyuşmayan veya kurumsal geçmişi doğrulanamayan girişimler "Yüksek Risk" (High Risk) olarak takılmaktadır.
2. **BT Port / SRM Siber Güvenlik ve Bulut Lokasyonu:** *SAMP* (AWS UK/IE), *Co-One* (Azure) ve *Grandperspective* örneklerinde olduğu gibi; girişimin altyapısının hangi bulutta/ülkede barındığı, alt alan adları (`subdomains`), SSL/TLS sertifika zinciri ve güvenlik başlıkları (HSTS, CSP) BT güvenlik onayını doğrudan etkiler.

---

## Varlık Türleri (Flowsint Types) ve Dönüşümler (Enrichers)

Flowsint mimarisindeki düğüm (`Node`) ve kenar (`Relationship`) yapısı Startup Radar'da şu şekilde modellenir:

```mermaid
flowchart LR
    ORG["Organization (Tüzel Kişilik)"] -->|OWNS_DOMAIN| DOM["Domain (Ana Alan Adı)"]
    ORG -->|REGISTERED_IN| REG["RegistryFiling (Sicil / LEI / Vergi)"]
    ORG -->|BACKED_BY| INV["Investor / CVC"]
    DOM -->|HAS_SSL_CERT| SSL["SslCertificate (crt.sh / SAN)"]
    DOM -->|HAS_SUBDOMAIN| SUB["Subdomain (api, app, cloud, portal)"]
    DOM -->|RESOLVES_TO| IP["Ip / ASN / CloudProvider (AWS, Azure, GCP)"]
    DOM -->|RUNS_TECH| TECH["WebsiteTech (HSTS, CSP, Server)"]
```

### Yerel Sıfır Maliyetli Enricher Aracı (`scripts/osint_enrich.py`)
Projede Flowsint'in `domain/to_dns`, `domain/to_ssl`, `domain/to_subdomains`, `website/to_technologies` ve `organization/to_infos` modüllerini **%100 Python standart kütüphanesiyle** çalıştıran hazır bir CLI aracı bulunur:

```powershell
cd startup-radar
python scripts/osint_enrich.py anybotics.com --ad "ANYbotics"
```

Bu komut hiçbir ücretli API anahtarı kullanmadan:
1. **RDAP (`rdap.org`):** Domain kuruluş tarihi, kayıt kuruluşu (registrar) ve ülke/durum kodlarını çeker.
2. **Canlı TLS/SSL (`ssl` + `socket`):** Sertifika sağlayıcısını, geçerlilik tarihlerini ve SAN (Subject Alternative Name) listesini doğrular.
3. **Certificate Transparency (`crt.sh` JSON API):** Girişimin halka açık alt alan adlarını (`portal.`, `api.`, `cloud.`, `demo.`, `eu.` vb.) tespit ederek bulut/SaaS mimarisi hakkında kanıt toplar.
4. **DNS / IP / Bulut Tespiti:** A/MX/TXT (SPF/DMARC) izlerini ve IP/sunucu bilgisini kontrol eder.
5. **HTTP Güvenlik Başlıkları:** `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options` ve sunucu teknolojisini tarar.
6. **Çıktı:** `raporlar/osint/<slug>_osint.md` altında **Mermaid Varlık Grafiği (Entity Graph)** + **KoçDiligence & BT Port Ön-Kontrol Raporu** üretir.

---

## OSINT İnceleme Kuralları (ECC `osint-investigation` Disiplini)

1. **Kanıt ile Hipotezi Ayır (`Separate Originals from Hypotheses`):**
   - Bir şirketin web sitesinde "Zürih, Londra ve Houston ofislerimiz" yazması **iddia**dır; İsviçre ZEFIX, İngiltere Companies House veya ABD SEC/eyalet sicilindeki kayıt **birincil kanıt**tır (`Tier 1`).
2. **İsim Benzerliği ve Tüzel Kişilik Ayrımı:**
   - Marka adı (Brand), bağlı ortaklık (Subsidiary) ve ana şirket (Parent) farklı varlıklardır. PoC sözleşmesi ve NDA hangi tüzel kişilikle imzalanacaksa o varlık doğrulanmalıdır.
3. **Pasif ve Yasal Sınırlar (`Scope & Trust`):**
   - Yalnızca halka açık kayıtlar ve pasif sorgular (`RDAP`, `crt.sh`, standart HTTPS başlıkları, resmi ticaret sicilleri) kullanılır. Aktif zafiyet taraması veya yetkisiz erişim kesinlikle yapılmaz.
4. **Tüpraş Gizliliği:**
   - Dış sorgularda yalnızca incelenen startup'ın domaini/adı kullanılır; Tüpraş iç bilgileri asla sorguya eklenmez.
