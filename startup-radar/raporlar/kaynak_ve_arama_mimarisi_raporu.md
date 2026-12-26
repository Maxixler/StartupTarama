# Çoklu-Ajan Kaynak Denetimi ve PoC / Startup / Vendor Arama Mimarisi Raporu

**Tarih:** 26 Aralık 2026  
**Kapsam:** Tüpraş Startup Radar (`data/atlas_data.json`, `data/kesif_kaynaklari.json`, `data/radar.json`, `scripts/kaynak_kalitesi.py`, `scripts/kesif.py`, `scripts/atlas_intel.py`, `web/kesif.html`)

---

## 1. Çoklu-Ajan Ağı Özeti (3 Paralel Uzman Ajan)

| Ajan Rolü | Denetim Kapsamı | Öne Çıkan Bulgular |
|---|---|---|
| **Publisher & Feed Quality Auditor** | `atlas_data.json` (1.994 haber, 441 yayıncı, 294 OpenAlex akademik yayın) | 442 çöp/konu dışı kayıt tespit edildi (216 endüstriyel dışı akademik yayın, 154 kara liste yayıncı, 20 Crunchbase profil stub'ı, 17 SEO pazar raporu/gürültü başlığı, 30 allowlist dışı web kaynağı, 5 hedef dışı alfabe). |
| **Primary Reference & URL Verifier** | `radar.json` (29 kayıt) ve `katalog_verisi.py` (127 şirket, 133 URL) | `katalog_verisi.py` içinde **0 bozuk formatlı URL**. `radar.json` içinde **Claroty'nin 3 mevcut URL'si HTTP 404** döndü, **ExRobotics `.global` domaini SSL hatası verdi** (`.com` canlı HTTP 200), `percepto.co` ise `percepto.com`'a yönleniyor. 11 kaydın tamamı derin Tier-1 ürün/sertifika/vaka URL'leriyle güncellendi. |
| **PoC vs Startup vs Vendor Architect** | `kesif.py` ve `katalog_verisi.py` sıralama ve sorgu mantığı | Tüm sorguların sabit `"startup"` kelimesi içermesi `vendor`/`poc` aramalarını kirletiyordu; kısa etiketlerde (`ut`) alt dize yanlış eşleşmesi vardı; tek tip sıralama erken girişimlerle olgun OEM'leri karıştırıyordu. |

---

## 2. Merkezi Kaynak Kalite Kapısı (`scripts/kaynak_kalitesi.py`)

Önceki ve temizlenmiş durum (`data/atlas_data.json`):

| Metrik | Önce | Sonra | Değişim |
|---|---:|---:|---:|
| Toplam Haber / Sinyal | 1.994 | **1.552** | -442 (-%22,2 gürültü temizlendi) |
| Tekil Yayıncı Sayısı | 441 | **273** | -168 (kanonikleştirme + kara liste) |
| Tier-1 (Uzman / Resmi / Akademik) | Etiketlenmemiş | **1.309 (%84,3)** | Doğrulandı |
| Tier-2 (Seçici Sektör / Ekonomi Basını) | Etiketlenmemiş | **243 (%15,7)** | Doğrulandı |

### Engellenen Başlıca Gürültü Kategorileri
- **SEO Pazar Raporu Fabrikaları:** `IndexBox`, `Fortune Business Insights`, `Global Market Insights`, `Market Research Future`, `ChemAnalyst`, `openPR.com` ve `"Market Size / Share / CAGR / Forecast 203x"` başlık kalıpları.
- **PR Bülten / İçerik Çiftlikleri:** `EIN News`, `ACCESS Newswire`, `GlobeNewswire`, `PR Newswire`, `WebWire`, `Adda247`, `SSBCrack`, `Wisevoter`, `yespress.io`, `omterra.com`, `ascendants.in`.
- **Borsa / Hisse Botları:** `Simply Wall St`, `Stock Titan`, `Zacks`, `Benzinga`, `Seeking Alpha`, `Investing.com`, `TradingView`, `Yahoo Finance`.
- **ABD Yerel TV & Kasaba Gazeteleri:** `WLWT`, `KPTV`, `KOIN.com`, `KHOU`, `KBAK`, `WBRZ`, `WEMU`, `WGNO`, `WMBF`, `Fox 10 News`, `Texarkana Today`, `Leesburg Daily Commercial`, `Oak Ridger`, `the wellsville sun`.
- **Sahte Teknik Eşleşmeler:** Nijerya `P&ID` tahkim davası (gerçek *Piping & Instrumentation Diagram* değil), soğuk hava deposu/dondurma fabrikası amonyak sızıntısı, ölüm ilanları ve Kolezyum lazer taraması.

---

## 3. Yenilenen RSS ve Uzman Yayın Kanalları

- **Kaldırılan Kırık RSS'ler:** `The Robot Report` (HTTP 403), `Inspectioneering` (HTTP 404), `Automation World` (HTTP 404). *(Bu yayınlar Google News `site:` uzman sorgularıyla çekilmeye devam ediyor.)*
- **Eklenen Canlı HTTP 200 RSS Kaynakları:** `Robotics & Automation News`, `IEEE Spectrum Robotics`, `Dark Reading`, `Tech.eu`, `EU-Startups`, `Crunchbase News`, `MIT News Engineering`.

---

## 4. PoC Arama vs. Startup Arama vs. Vendor Arama Değerlendirmesi

| Boyut | PoC Arama (`poc`) | Startup Arama (`startup`) | Vendor Arama (`vendor`) |
|---|---|---|---|
| **Kurumsal Amaç** | 10-30K EUR bütçeyle sahada 4-6 haftalık ölçülebilir pilot | Erken/büyüme aşama deep-tech & Tüpraş Ventures CVC radarı | Kritik ünite / uzun vadeli kurumsal tedarik & OEM |
| **Olgunluk Sınıfı** | `poc_scaleup` (TRL 7-9 + ATEX/On-Prem/RaaS) | `startup` (Seed - Series B, spin-off/patent) | `olgun_vendor` (TRL 9, Scale-up/Public/Series D+/2010 öncesi) |
| **Dış Canlı Sorgu Stratejisi** | `(pilot OR RaaS OR "case study" OR deployment)` + rafineride `ATEX` | `(startup OR "Series A" OR Seed OR "spin-off" OR patent)` | `"startup"` kelimesi temizlenir; `(OEM OR enterprise OR commercial OR certified)` |
| **OpenAlex Akademik API** | Kapalı (gürültüyü önler) | Aktif (sıkı endüstriyel alaka filtresiyle) | Kapalı |
| **Örnek Katalog Adayları** | `ANYbotics`, `Flyability`, `ExRobotics`, `Imubit` | `MapperX`, `Knowron`, `Voliro`, `Inductosense`, `OXCCU` | `Claroty`, `Gecko Robotics`, `Permasense`, `Cenosco`, `Advenica` |

---

## 5. Geliştirme Notları (Sonraki Faz Önerileri)
1. **Gerçek URL Sağlık Otomasyonu:** `radar.py verify` içine isteğe bağlı `--check-urls` bayrağı eklenerek ayda bir 29 radar kaydındaki HTTP 404/SSL kırılmaları otomatik yakalanabilir (`anybotics.com` Cloudflare 403'ü hariç tutularak).
2. **Kurumsal Vendor Şablonu:** `Vendor Arama` modunda bulunan `olgun_vendor` şirketleri için Açık İnovasyon PoC soruları yerine *SLA, yerel yedek parça, ISO 9001/IEC 62443 ve referans tesis sayısı* odaklı ayrı bir tedarikçi ön-eleme kartı eklenebilir.
3. **Sektörel Haber Tekilleştirme:** Google News ile doğrudan RSS'ten aynı gün gelen benzer başlıklar için token-Jaccard benzerlik eşiği (`>= 0.72`) eklenerek aynı fonlama turunun iki kez listelenmesi engellenebilir.
