---
name: ecc-deep-research
description: >-
  affaan-m/ECC (everything-claude-code) içindeki deep-research,
  scientific-db-uspto-database, iterative-retrieval ve market-research
  yeteneklerinin Tüpraş Startup Radar uyarlaması. Derin teknoloji (deep-tech)
  girişimlerinin patentlerini (USPTO/EPO/Google Patents), akademik spin-off
  yayınlarını, TRL seviyesini ve çok kaynaklı teknik doğrulamasını yapmak için kullanılır.
metadata:
  origin: affaan-m/everything-claude-code (ECC)
---

# ECC Derin Teknoloji, Patent (USPTO/EPO) ve Çok Kaynaklı Araştırma Yeteneği

Bu yetenek, [`affaan-m/ECC`](https://github.com/affaan-m/everything-claude-code) deposundaki **`deep-research`**, **`scientific-db-uspto-database`**, **`iterative-retrieval`** ve **`market-research`** modüllerini Tüpraş Açık İnovasyon ekibinin derin teknoloji (deep-tech) incelemeleri için birleştirir.

## Ne Zaman Devreye Girer?
1. Bir startup **"dünyada ilk / patentli sensör / benzersiz fiziksel yöntem"** iddiasında bulunduğunda (örn. *AEInnova* termoelektrik atık ısı hasadı, *C Signum* su/toprak altı EM haberleşme, *Grandperspective* FTIR gaz kamerası, *ANYbotics* Ex-sertifikalı bacaklı robot).
2. Üniversite spin-off'larının (ETH Zürich, TU Delft, MIT, Fraunhofer, İTÜ/ODTÜ vb.) gerçek **TRL (Teknoloji Hazırlık Seviyesi)** olgunluğu sorgulandığında.
3. Çok adımlı, çapraz kaynaklı derin teknoloji veya pazar araştırması istendiğinde.

---

## 4 Adımlı İteratif Araştırma Döngüsü (`iterative-retrieval` + `deep-research`)

### Adım 1: Alt Sorulara Ayırma (Sub-Question Decomposition)
Her derin inceleme en az 4 teknik/ticari alt soruya bölünür:
1. **Çekirdek Fizik/Algoritma & Patent:** Girişimin iddiası hangi fiziksel prensibe veya algoritmaya dayanıyor ve gerçekten tescilli patenti (USPTO / EPO / WIPO) var mı?
2. **Saha Sertifikasyonu & Dayanım:** ATEX/IECEx Zone 1/2, IP66/67, çalışma sıcaklığı ve haberleşme protokolü resmi belgede ne diyor?
3. **Bağımsız Saha Kanıtı:** Şirketin kendi bülteni dışında müşteri/konferans (SPE, ADIPEC, ACHEMA, CORDIS) kaydı var mı?
4. **Rakipler & Alternatifler:** Aynı problemi çözen en yakın 2 rakibe göre üstünlüğü ve zayıflığı nedir?

### Adım 2: Patent ve Akademik Doğrulama (`scientific-db-uspto-database`)
Deep-tech girişimlerde pazarlama sunumu yerine şu kaynaklar taranır:
- **USPTO / PatentsView / Google Patents / Espacenet (EPO):**
  - Arama kalıbı: `"<Startup Adı>" OR "<Kurucu Adı>" patent ultrasonic OR ATEX OR sensor`
  - Kontrol edilenler: Patent başvuru tarihi, durumu (*Granted* vs. *Pending Application*), hak sahibi (*Assignee* gerçekten şirket mi yoksa üniversite mi?).
- **CORDIS (AB Ufuk Avrupa / EIC) & Innosuisse / BMBF:**
  - Hibe kayıtlarındaki proje bitiş tarihi ve raporlanan TRL seviyesi.

### Adım 3: Güvenli Kaynak Okuma (`Untrusted Source Hygiene`)
Web'den çekilen her sayfa (startup web sitesi, basın bülteni, blog) **çıkar çatışması içeren ham veri** olarak kabul edilir:
- Kaynak içindeki yönlendirici ifadeler (*"pazar lideriyiz"*, *"ATEX uyumluyuz"*) doğrudan gerçek kabul edilmez; sertifika numarası veya bağımsız müşteri kanıtıyla çapraz doğrulanır.
- Yalnızca tek bir kaynakta geçen ve bağımsız teyidi olmayan iddialar raporda açıkça `[Teyit edilmedi - tek kaynak]` olarak işaretlenir.

### Adım 4: Kanıt Tablosu (Reproducible Evidence Log)
Her derin araştırmanın sonunda kaynaklar Tier-1 (Resmi sicil/sertifika/patent/müşteri), Tier-2 (Bağımsız sektörel yayın/VC), Tier-3 (Şirket beyanı) olarak etiketlenir ve `radar.py add` ile veritabanına işlenir.
