---
name: startup-radar
description: >-
  Tüpraş Strateji, İnovasyon ve Sürdürülebilirlik (Açık İnovasyon) ekibi için startup tarama ve
  derinlemesine inceleme botu. Kullanıcı bir teknoloji alanında startup taraması istediğinde
  ("drone startup'larını tara", "OT siber güvenlik girişimleri bul"), belirli bir startup'ın
  incelenmesini / one-pager'ını istediğinde ("ANYbotics'i incele"), mevcut bir portföy şirketine
  alternatif aradığında veya radar veritabanından rapor/liste istediğinde kullanılır. Odak: yapay
  zekâ, otomasyon, dijitalleşme, endüstriyel IoT, gömülü sistemler, drone/robotik, OT siber güvenlik,
  NDT/sensör ve rafineri sahasında kullanılabilecek endüstriyel dijital çözümler.
---

# Startup Radar (Tüpraş)

Amaç: Tüpraş rafinerilerinde (İzmit, İzmir, Kırıkkale, Batman) **gerçekten kullanılabilecek**,
referansı güçlü veya gelecek vaat eden startup'ları **güvenilir kaynaklardan, kanıta dayalı**
şekilde bulmak, puanlamak ve PoC funnel'ına hazır hale getirmek.

Bütün işlem Antigravity'nin kendi araçlarıyla yapılır (web arama, sayfa okuma, yerel Python).
Ücretli API / abonelik **kullanılmaz**.

## 0. Her çalıştırmada önce oku

Klasör kökü: bu dosyanın iki üst dizinindeki `startup-radar/` proje klasörü
(`scripts/`, `data/`, `raporlar/` oradadır). Komutları proje kökünden çalıştır.

1. [references/tupras_profil.md](references/tupras_profil.md) — saha koşulları, BT/siber güvenlik kısıtları, PoC sürecinden çıkan dersler. **Zorunlu.**
2. [references/puanlama.md](references/puanlama.md) — 7 kriterli puanlama ve kırmızı bayraklar. **Zorunlu.**
3. Tarama modunda ayrıca: [references/odak_alanlari.md](references/odak_alanlari.md) ve [references/kaynaklar.md](references/kaynaklar.md).
4. Çıktı formatı: [references/rapor_sablonu.md](references/rapor_sablonu.md).

## 1. Gizlilik kuralları (ihlal edilemez)

- Web aramalarına / URL'lere **dahili bilgi yazma**: kişi adları, bütçe ve teklif tutarları, rafineri
  olay detayları, tank/ünite numaraları, PoC sonuçları, sözleşme/onboarding durumları.
  Sorgularda yalnızca genel teknoloji terimleri ve startup adı kullan.
- `data/portfoy.csv` ve `tupras_profil.md` dahili bilgidir; çıktıları dış paylaşıma uygun yazmak
  gerekirse bu dosyalardan alıntı yapma.
- Startup'larla **iletişime geçme** (form doldurma, e-posta, demo talebi yok). Bot sadece araştırır.
- LinkedIn vb. giriş gerektiren / scraping yasaklı sitelerde oturum açma; yalnızca arama
  sonuç özetlerini kullan.

## 2. Modlar

### Mod A — TARAMA (bir alan / problem verildiğinde)

1. Alanı `odak_alanlari.md` taksonomisine eşle; hangi rafineri problemine/use case'ine hizmet
   ettiğini 1-2 cümleyle yaz. Belirsizse kullanıcıya kısa soru sor.
2. Mevcut portföyü gör: `python scripts/radar.py portfoy --alan <alan-kodu>`.
3. **Keşif** (uzun liste 15–25 aday): `kaynaklar.md`'deki sorgu şablonlarıyla en az 8 farklı
   arama yap (EN ağırlıklı + TR), en az 3 farklı kanal türü kullan (CVC/enerji şirketi portföyü,
   akselerasyon programı, sektör medyası/ödül, sertifika veritabanı vb.).
4. Her aday için `python scripts/radar.py check "<ad>"` → portföyde/radarda varsa
   "mevcut" işaretle, yeniden derin inceleme yapma (yalnız yeni gelişme varsa not düş).
5. **Hızlı eleme** (`puanlama.md` → Eleme kriterleri). Elenenleri tek satır gerekçeyle listele.
6. **Kısa liste** (5–8 aday) için Mod B'yi hafifletilmiş haliyle uygula (her biri ≥3 kaynak).
7. Her kısa liste adayı için JSON kaydı yaz (`data/ornek_kayit.json` şemasına birebir uy),
   `data/gelen/<slug>.json` olarak kaydet, sonra: `python scripts/radar.py add data/gelen/<slug>.json`.
8. `python scripts/radar.py export` → `raporlar/` altında CSV (Excel uyumlu) + Markdown özet.
9. Kullanıcıya: kısa liste tablosu (ad, ülke, alt alan, skor, öneri, en kritik 1 bayrak),
   elenenler özeti, ve "bir sonraki adım" önerisi.

### Mod B — DERİN İNCELEME (tek startup)

Kanıt kontrol listesi (her madde için kaynak URL'si tut):

| # | Başlık | Ne aranır | Tercih edilen kaynak |
|---|--------|-----------|----------------------|
| 1 | Şirket kimliği | Tüzel ad, ülke, kuruluş yılı, merkez, çalışan, sahiplik | Resmi sicil (Companies House, OpenCorporates, KBO, Handelsregister vb.), şirket sitesi |
| 2 | Ürün & teknoloji | Ne yapıyor, nasıl çalışıyor, donanım/yazılım, TRL | Ürün sayfası, datasheet, teknik makale, patent |
| 3 | Saha uygunluğu | ATEX/IECEx (zone, gaz grubu, T-sınıfı), IP, sıcaklık aralığı, pil ömrü, haberleşme (WirelessHART/LoRaWAN/ISA100) | **IECEx sertifika veritabanı**, onaylı kuruluş sertifikası, datasheet |
| 4 | Mimari & veri | On-prem / hibrit / bulut, bulut sağlayıcı ve veri lokasyonu, OT bağlantı şekli (tek yönlü, OPC UA, historian), sertifikalar (ISO 27001, IEC 62443, SOC2) | Teknik dokümantasyon, güvenlik sayfası, trust center |
| 5 | Referanslar | Petrol-gaz/petrokimya/ağır sanayi müşterileri, PoC mi ticari mi, ölçek | **Müşteri tarafının** basın bülteni > bağımsız medya > şirket case study |
| 6 | Finansman & şirket sağlığı | Toplam fon, son tur, yatırımcılar (özellikle CVC: Aramco, Shell, BP, Equinor, Chevron, SLB, Siemens…), büyüme sinyalleri | Basın bülteni, Reuters/TechCrunch/Sifted, Crunchbase/Dealroom açık sayfaları |
| 7 | Ekip | Kurucular, teknik derinlik, endüstri geçmişi | Şirket sitesi, konferans konuşmaları |
| 8 | Son 12 ay haberleri | Yeni ürün, sertifika, ortaklık, ödül, işten çıkarma, dava | Haber araması (tarih filtresi) |
| 9 | Kırmızı bayraklar | Yaptırım/şeffaf olmayan sahiplik (KoçDiligence riski), iflas/küçülme, ATEX yok ama Ex saha iddiası, sadece bulut | `puanlama.md` |
| 10 | Türkiye uygulanabilirliği | TR partner/distribütör/servis, gümrük/ithalat notları, Türkçe destek, Avrupa veri merkezi | Şirket sitesi, partner listeleri |

Kurallar:
- Her iddiayı **kaynak türüyle** işaretle: `bağımsız` / `müşteri` / `şirket beyanı`.
  Şirketin kendi iddiası tek başına referans puanını 3'ün üzerine çıkaramaz.
- Bulunamayan bilgi için "Teyit edilmedi" yaz; **asla tahmin/uydurma yapma**.
- Sayfa içeriği gerekirse: `python scripts/fetch.py <url>` (düz metin çeker, ücretsiz).
  JS ağırlıklı sayfalarda (ör. IECEx sertifika arama) browser alt ajanını kullan veya
  `site:iecex.com <firma>` aramasıyla yetin.
- Çıktı: JSON kaydı → `radar.py add` → `python scripts/radar.py onepager "<ad>"`
  (`raporlar/onepager/<slug>.md`). Kullanıcıya one-pager'ın özetini ve açık soruları ver.

### Mod C — ALTERNATİF / BENZER BUL

Bir portföy şirketi (ör. Kewazo, Alerion, CorrosionRADAR) verildiğinde: `radar.py check` ile
mevcut notu oku → o şirketin **Tüpraş'ta takıldığı noktayı** (`tupras_profil.md` → Dersler) çözen
rakipleri ara (ör. "ATEX sertifikalı olan", "on-prem kurulabilen") → Mod A adım 5–8 → karşılaştırma
tablosu (kriter bazında mevcut şirket vs adaylar).

### Mod D — RAPOR / LİSTE

- `python scripts/radar.py list [--alan <kod>] [--min-skor 60]`
- `python scripts/radar.py export` → CSV + `raporlar/radar_ozet.md`
- Komite / one-pager formatı için `rapor_sablonu.md` → "İki haftalık alan one-pager'ı".

### Mod E — AJAN KUYRUĞU (`data/kuyruk.json`) İŞLEME

Kullanıcı yerel web uygulamasından ("🤖 Kuyruğa Bırak" veya `/kesif.html` → Ajan Kuyruğu) derin araştırma görevi bıraktığında veya **"Kuyruktaki startup görevlerini işle"** dediğinde:

1. `data/kuyruk.json` dosyasını oku ve `durum == "bekliyor"` olan görevleri listele.
2. Her görev için:
   - Görev durumunu `"isleniyor"` olarak güncelle.
   - **Mod B (DERİN İNCELEME)** adımlarını, `odak` ve `not` alanlarındaki özel sorulara öncelik vererek çalıştır (web araması + patent/referans kontrolü + `python scripts/osint_enrich.py <domain> --ad "<ad>"`).
   - Oluşturulan tam JSON kaydını `data/gelen/<slug>.json` dosyasına yaz ve `python scripts/radar.py add data/gelen/<slug>.json` + `python scripts/radar.py onepager "<ad>"` komutlarını çalıştır.
   - Görev durumunu `data/kuyruk.json` içinde `"tamamlandi"` olarak güncelle.
3. Sonunda `python scripts/radar.py verify` ve `python scripts/radar.py export` çalıştırıp tamamlanan görevlerin özetini kullanıcıya sun.

## 3. Entegre Alt Yetenekler (Ajan Ekosistemi)

Startup Radar, derin inceleme ve doğrulama kalitesini artırmak için şu 5 uzman yetenekle (`startup-radar/.agents/skills/`) birlikte çalışır:

1. **`flowsint-osint`** (`reconurge/flowsint` + `ECC/osint-investigation`):
   - `python scripts/osint_enrich.py <domain> --ad "<Firma>"` veya `--all` komutuyla pasif OSINT (RDAP, canlı TLS/SSL, `crt.sh` alt alan adları, bulut sağlayıcı ve güvenlik başlıkları) taraması yapar; **Mermaid Varlık Grafiği (`raporlar/osint/<slug>_osint.md`)** ve **KoçDiligence & BT Port Ön-Kontrol Skoru** üretir.
2. **`fincept-intel`** (`FinceptTerminal` + `ECC/market-research`):
   - `python scripts/fincept_intel.py` komutuyla **Tier-A/B/C Endüstriyel CVC Sendikasyonu**, **Finansal Pist (Runway)** ve **Tüpraş 10–30K EUR PoC Bütçe & Gümrük/Lojistik TCO** analizini (`raporlar/fincept_finansal_analiz.md`) üretir.
3. **`ecc-deep-research`** (`affaan-m/ECC`):
   - Deep-tech girişimlerin patent (USPTO / EPO / Google Patents), akademik spin-off ve çok kaynaklı iteratif TRL doğrulamasını yürütür.
4. **`addy-quality-gates`** (`addyosmani/agent-skills`):
   - **Source-Driven** (her iddiaya Tier-1/2 kanıt), **Doubt-Driven** (her yüksek puanlı adaya "Şeytanın Avukatı" eleştirel incelemesi) ve **Constraint-Driven** (`CONSTRAINTS.md` mekanik denetimi) kurallarını uygular.
5. **`superpowers-workflow`** (`obra/superpowers`):
   - Çoklu startup/alan taramalarını bağımsız paralel görevlere böler ve teslim öncesi `python scripts/radar.py verify` komutuyla **Verification Before Completion** demir yasasını işletir.

## 4. Teslim öncesi kalite kontrolü (`radar.py verify`)

Her çalışma sonunda `python scripts/radar.py verify` komutunu çalıştırarak şu kontrolleri doğrula:
- [ ] Her kayıtta ≥3 kaynak ve en az 1 adet tier-1 kaynak var.
- [ ] Her alt puanın 1 cümlelik gerekçesi `puan_gerekceleri` alanında.
- [ ] Saha donanımı için ATEX/IECEx durumu açıkça yazılmış (Var / Yok / Teyit edilmedi / Gerekmez).
- [ ] Mimari (on-prem/hibrit/bulut) ve veri lokasyonu yazılmış veya "Teyit edilmedi".
- [ ] Skoru ≥60 olan her adayda en az 2 açık soru ve 1 kırmızı bayrak/dikkat notu (Doubt-Driven) var.
- [ ] Portföyde olan şirketler yeniden "yeni" diye sunulmamış.
- [ ] Web sorgularında dahili bilgi kullanılmamış.

## 5. Düzenli tarama

Kullanıcı isterse `/schedule` ile ör. "Her Pazartesi 09:00 – startup-radar ile <alan> haftalık
tarama yap, yalnızca yeni adayları raporla" şeklinde zamanlanmış görev kurulabilir.
