---
name: addy-quality-gates
description: >-
  Addy Osmani'nin agent-skills (source-driven-development, doubt-driven-development,
  constraint-driven-development, security-auditor) prensiplerinin Tüpraş Startup
  Radar uyarlaması. Bir startup'a 'Öncelikli' veya 'Kısa liste' demeden önce
  Şeytanın Avukatı (Adversarial Doubt) incelemesi yapmak, her iddiayı kaynağa
  bağlamak (Source-Driven) ve CONSTRAINTS.md kurallarını korumak için kullanılır.
metadata:
  origin: addyosmani/agent-skills
---

# Addy Osmani Kalite Kapıları: Source-Driven, Doubt-Driven & Constraint-Driven

Bu yetenek, [`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills) deposundaki üç temel mühendislik ve karar disiplinini Tüpraş Startup Radar'a uygular:

1. **Source-Driven (Kaynak Odaklı Doğrulama):** Hafızadan veya pazarlama özetinden değil, birincil teknik doküman ve resmi kayıtlardan (`Tier 1 / Tier 2`) kanıt göstererek karar üretmek.
2. **Doubt-Driven (Şüphe / Şeytanın Avukatı Odaklı İnceleme):** Bir startup'a yüksek puan (`>= 60`) vermeden önce, "Bu PoC Tüpraş rafinerisinde neden başarısız olur?" sorusunu soran karşıt (adversarial) bir inceleme turu yürütmek.
3. **Constraint-Driven (Kısıt Odaklı Kalite Çıtası):** Proje kökündeki `CONSTRAINTS.md` kurallarını mekanik olarak (`python scripts/radar.py verify`) denetlemek ve kalite çıtasının sessizce düşürülmesini engellemek.

---

## 1. Doubt-Driven (Şeytanın Avukatı) İnceleme Döngüsü

Bir startup için One-Pager veya kısa liste önerisi oluştururken, son kararı vermeden önce şu 5 adımlı **Doubt (Şüphe) Döngüsü** çalıştırılır:

```text
[1. İDDİA (CLAIM)] ──► [2. KANIT PAKETİ] ──► [3. ŞEYTANIN AVUKATI (DOUBT)] ──► [4. UZLAŞTIRMA] ──► [5. KARAR]
```

### Şeytanın Avukatı Kontrol Listesi (Her Aday İçin Zorunlu):
Adayı onaylamak yerine **elemek için** şu 6 soruyu sor:
1. **ATEX Boşluğu:** "ATEX sertifikalı" deniyor ama sadece Zone 2 mi, yoksa Zone 1 de var mı? Gas Group IIA/IIB mi, yoksa hidrojen üniteleri için IIC gerekiyor mu?
2. **Gizli Bulut Bağımlılığı:** "On-prem çalışır" deniyor ama model eğitimi, lisans doğrulaması veya telemetri için dışarıya (ABD/AB bulutuna) port açılması gerekiyor mu? (*Archimetis / Grandperspective / UptimeAI* dersi)
3. **Gümrük ve Batarya Engeli:** Cihaz Türkiye'ye gelirken Lityum batarya (UN 3480), radyo frekansı (BTK/CE) veya GTİP nedeniyle gümrükte takılır mı? (*AEInnova / Aloxy* dersi)
4. **Saha Altyapı Maliyeti:** "Kablosuz" deniyor ama rafineride mevcut olmayan özel bir gateway (LoRaWAN baz istasyonu vb.) veya iskele/kablo çekimi gerektiriyor mu?
5. **Logo Tiyatrosu:** Referans listesindeki enerji devleri gerçek ticari müşteri mi, yoksa sadece bir hızlandırma programındaki (accelerator) mentor logoları mı?
6. **KoçDiligence Riski:** Şirketin tüzel kişiliği, kurucuları ve kayıtlı adresi resmi sicilde şeffaf mı? (*Archimetis / Nexterity* dersi)

Bulunan her açık, JSON kaydındaki `kirmizi_bayraklar` ve `acik_sorular` alanlarına işlenir.

---

## 2. Source-Driven (Kaynak Odaklılık) Kuralları
- **"Sanırım / Muhtemelen / Genelde"** ifadeleri yasaktır. Doğrulanamayan her teknik detay `"Teyit edilmedi"` olarak yazılır ve ilk toplantı sorularına (`acik_sorular`) eklenir.
- Her startup kaydında en az **3 bağımsız URL** ve en az **1 adet Tier-1 kaynak** (resmi sertifika, patent, ticaret sicili, müşteri vaka çalışması) bulunmalıdır.

---

## 3. Constraint-Driven (`CONSTRAINTS.md`) Mekanik Denetimi
Her veri ekleme veya kod değişikliği sonrasında şu komut çalıştırılarak tüm kısıtların sağlandığı doğrulanır:

```powershell
cd startup-radar
python scripts/radar.py verify
```
