# Çoklu Alt-Ajan Keşif Orkestratörü, SQLite + Google Drive / AI Pro Veritabanı ve Kalıcı Oturum Hafızası Planı

> **Proje:** Tüpraş Startup Radar (`C:\Users\erenk\OneDrive\Masaüstü\yazilim\Tarama\StartupTarama\startup-radar`)
> **Tarih:** 2026-12-26
> **Kısıtlar:** `CONSTRAINTS.md` uyarınca sıfır harici Python bağımlılığı (`pip install` yok, yalnızca stdlib), iç verilerin dış aramaya/buluta sızdırılmaması (`baglam_gizlilik_temizle`), `portfoy.csv` (60) ve `radar.json` (29) korunması, Hallmark `sloplint.mjs` (`0 FAIL, 0 REFLEX, 0 WARN`).

---

## 1. Mevcut Kök Neden Analizi

1. **Coğrafya ve Bileşik Niyet Körlüğü:** Eski `kesif.baglam_ara()` fonksiyonu `"UT ölçüm probu üreten startup vendorları tara ASYA pazarında"` gibi bir prompttaki bölge filtresini (`ASYA`) ve bileşik niyeti (`startup vendorları`) ayrıştırmıyordu; bu nedenle İngiltere/ABD ağırlıklı sonuçlar öne çıkıyor, Asya üretici/girişimleri eksik kalıyordu.
2. **Tek Katmanlı Yüzeysel Tarama & Yayıncı Domain Hatası:** Sabit RSS sorgusu tek akışta çalışıyor, Google News RSS'teki `<source url>` haber yayıncısı domainini yanlışlıkla `aday_domain` alanına yazıyor ve bulunan şirket web sitelerini canlı doğrulamıyordu.
3. **Kalıcı Olmayan Arayüz Belleği:** `/kesif.html` ve `/` (`index.html`) sayfalarından çıkıldığında aktif arama metni, alt-ajan çıktıları, bulunan startup listesi ve doldurulmuş Stüdyo taslağı yalnızca RAM'de tutulduğu için siliniyordu.
4. **İlişkisel Veritabanı ve Bulut Yedeği Eksikliği:** JSON dosyalarına ek olarak sorgulanabilir yerel `SQLite (WAL)` veritabanı, otomatik oturum/taslak geçmişi ve Google Drive / Google One AI Pro senkron köprüsü bulunmuyordu.

---

## 2. Hedef Mimari

```mermaid
flowchart TD
    U["Kullanıcı Promptu (Ör: UT ölçüm probu startup vendorları ASYA)"] --> A0["Ajan-0: Gizlilik Kalkanı + Bölge/Niyet/Teknik Ayrıştırıcı (0 Token)"]
    A0 --> P1["Ajan-1: Kurumsal Hafıza & Bölgesel Katalog (0 Token)"]
    A0 --> P2["Ajan-2: Bölgesel Canlı Web & Domain Keşfi (0 Token)"]
    A0 --> P3["Ajan-3: Sektör Basını, Patent & OpenAlex Spin-Off (0 Token)"]
    P2 --> A4["Ajan-4: Canlı Site Doğrulayıcı & Şeytanın Avukatı (0 Token)"]
    P1 --> S["Birleştirme & Bölge Ayrımı (Ana Liste vs Küresel Referans)"]
    A4 --> S
    P3 --> S
    S --> A5["Ajan-5 (Opsiyonel): Google AI Pro Gemini Flash-Lite Sentez (<1K Token)"]
    A5 --> DB["SQLite WAL Veritabanı (radar_veritabani.sqlite3)"]
    DB --> UI["Kalıcı Keşif & Stüdyo Arayüzü (Sayfadan Çıkınca Silinmez)"]
    DB --> GD["Google Drive Masaüstü Yedeği + Google Sheets Apps Script Köprüsü"]
```

### Token Ekonomisi Stratejisi
- **Varsayılan Yerel Mod (`0 Token`):** Ajan-0, Ajan-1, Ajan-2, Ajan-3 ve Ajan-4 tamamen deterministik kurallar, paralel canlı web araması ve HTML/metadata doğrulamasıyla çalışır (**0 API token** harcar).
- **Hibrit Google One AI Pro Modu (`< 1.000 Token`):** İsteğe bağlı olarak Google AI Studio üzerinden alınan aylık kredi/API anahtarıyla yalnızca **Ajan-5 (`gemini-2.5-flash-lite`)** çalışır; ham HTML değil, gizlilik maskesinden geçmiş kısa prompt ve ilk 12 adayın tek satırlık özeti gönderilerek maliyet minimumda tutulur.

### Veritabanı & Google Drive / Google One AI Pro Seçenekleri
- **Birincil Veritabanı (Yerel & Hızlı):** `data/radar_veritabani.sqlite3` (`WAL` modu, 5 tablo: `kesif_oturumlari`, `alt_ajan_loglari`, `studyo_taslaklari`, `startup_kayitlari`, `bulut_senkron_gecmisi`).
- **Google Drive Masaüstü Senkronu:** Bilgisayarda bağlı Google Drive klasörüne (`G:\Drive'ım\Tupras_Startup_Radar_DB` veya seçilen yol) `sqlite3.backup()` ile kilitsiz canlı veritabanı ve JSON yedekleri.
- **Google One AI Pro (5 TB Drive + Google Sheets) Köprüsü:** Kullanıcının Google Drive'ında açacağı E-Tablo içine yapıştıracağı hazır Google Apps Script şablonu (`Radar_Degerlendirilenler`, `Aday_Havuzu`, `Kesif_Oturumlari` sekmeleri + Drive JSON yedeği; iç notlar varsayılan maskeli).

---

## 3. Adım Adım Uygulama Planı

- [x] **Adım 1:** Plan `.md` dokümanını oluştur, `gelistirme_plani.md` artifact'ına Faz 5'i ekle ve `.gitignore` dosyasını (`yerel_ayarlar.json`, `*.sqlite3*`) güncelle.
- [x] **Adım 2:** `scripts/veritabani.py` modülünü yaz (SQLite WAL şeması, oturum/taslak kalıcılığı, JSON senkronizasyonu, maskeli ayarlar, Google Drive masaüstü yedeği, Apps Script webhook köprüsü ve şablon).
- [x] **Adım 3:** `scripts/katalog_verisi.py` içine doğrulanmış Asya UT/NDT şirketlerini ekle (`Detect Technologies`, `Japan Probe`, `HiBot`, `Planys Technologies`, `Doppler Electronic Technologies`, `EECI`, `Terra Drone`) ve `scripts/kesif_orkestrator.py` çoklu alt-ajan orkestratörünü kur.
- [x] **Adım 4:** `scripts/kesif.py`, `scripts/web_app.py` ve `scripts/export_demo.py` dosyalarını yeni orkestratör, kalıcı oturum/taslak API uçları ve veritabanı/Drive uçlarıyla entegre et.
- [x] **Adım 5:** `web/kesif.html` (otomatik oturum geri yükleme, kayıtlı geçmiş şeridi, alt-ajan özeti, bölge dışı küresel referanslar, `Veritabanı & Drive` sekmesi) ve `web/index.html` (otomatik Stüdyo taslak kaydetme/geri yükleme) arayüzlerini Hallmark kurallarına uyarak güncelle.
- [x] **Adım 6:** `tests/test_radar_suite.py` testlerini genişlet; `unittest`, `radar.py verify`, `sloplint.mjs --kept`, `export_demo.py` ve canlı tarayıcı doğrulamasını (Asya UT prob araması + sayfa değişiminde kalıcılık + `Veritabanı & Drive` sekmesi) çalıştır.

---

## 4. Doğrulama Kriterleri

- `"UT ölçüm probu üreten startup vendorları tara ASYA pazarında"` sorgusu `bolge_kodu = "asya"` ve `hibrit_startup_vendor` olarak ayrıştırılmalı; Asya UT/NDT şirketleri ana listede, Avrupa/ABD şirketleri `kuresel_referanslar` altında görünmeli.
- Sayfadan çıkıp geri dönüldüğünde hem `/kesif.html` son arama sonucu hem `/` aktif Stüdyo taslağı otomatik geri gelmeli.
- `python -m unittest discover -s tests -v`, `python scripts/radar.py verify` (Exit 0) ve `sloplint.mjs` (`0 FAIL, 0 REFLEX, 0 WARN`) temiz geçmeli.
