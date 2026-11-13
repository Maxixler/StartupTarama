---
name: superpowers-workflow
description: >-
  obra/superpowers (dispatching-parallel-agents, verification-before-completion,
  brainstorming, writing-plans) metodolojisinin Tüpraş Startup Radar uyarlaması.
  Çoklu odak alanı veya çoklu startup taramalarını bağımsız paralel görevlere
  bölmek ve 'kanıt olmadan tamamlandı dememe' (Verification Before Completion)
  demir yasasını uygulamak için kullanılır.
metadata:
  origin: obra/superpowers
---

# Superpowers İş Akışı: Paralel Tarama ve Kanıt Öncelikli Tamamlama

Bu yetenek, [`obra/superpowers`](https://github.com/obra/superpowers) projesinin **Paralel Görev Dağıtımı (`dispatching-parallel-agents`)** ve **Tamamlama Öncesi Doğrulama (`verification-before-completion`)** prensiplerini Tüpraş Startup Radar iş akışına entegre eder.

---

## 1. Demir Yasa: Kanıt Olmadan "Tamamlandı" Demek Yasaktır (`verification-before-completion`)

Kullanıcıya bir startup taramasının, derin incelemenin veya rapor güncellemesinin bittiğini söylemeden önce şu **5 Adımlı Kapı Fonksiyonu (Gate Function)** zorunludur:

1. **TANIMLA (IDENTIFY):** Hangi komut bu işin eksiksiz yapıldığını kanıtlar?
   - `python scripts/radar.py verify` (Veritabanı şeması, puanlama kuralları, Tier-1 kaynak şartı ve `CONSTRAINTS.md` kontrolü)
   - `python scripts/radar.py export` (CSV, Markdown özet ve `radar_panel.html` üretimi)
2. **ÇALIŞTIR (RUN):** Komutu tahmin etme; terminalde gerçek zamanlı çalıştır.
3. **OKU (READ):** Çıktıyı ve çıkış kodunu (`exit code 0`) kontrol et; uyarı (`⚠`) veya hata (`✗`) var mı bak.
4. **DOĞRULA (VERIFY):** Üretilen dosyaların (`raporlar/onepager/*.md`, `raporlar/radar_panel.html`, `raporlar/osint/*.md`) diskte oluştuğunu teyit et.
5. **RAPORLA (CLAIM):** Ancak doğrulama çıktısını gördükten sonra kullanıcıya sonucu ve tıklanabilir dosya bağlantılarını sun.

---

## 2. Çoklu Startup / Çoklu Alan Paralel Araştırma (`dispatching-parallel-agents`)

Kullanıcı birden fazla bağımsız startup'ın incelenmesini (örn. *"Percepto, Flyability ve Voliro'yu incele"*) veya birden fazla teknoloji alanının taranmasını istediğinde:

### Ne Zaman Paralel Bölünür?
- İncelenecek 2 veya daha fazla startup/alan birbirinden bağımsızsa,
- Her birinin web araması ve OSINT kontrolü diğerinin sonucunu beklemiyorsa.

### Uygulama Kalıbı:
1. **Tekillik Ön-Kontrolü:** Önce tüm adaylar için `python scripts/radar.py check "<Aday>"` çalıştırılarak mevcut portföy (`portfoy.csv`) durumu netleştirilir.
2. **Bağımsız Paketleme:** Her aday için ayrı JSON dosyası (`data/gelen/<slug>.json`) ve ayrı OSINT zenginleştirmesi (`python scripts/osint_enrich.py <domain>`) üretilir; ortak tek bir dosyaya aynı anda yazılmaz (shared-state çakışması önlenir).
3. **Merkezi Birleştirme ve Doğrulama:** Tüm adaylar `radar.py add` ile eklendikten sonra `radar.py compare`, `radar.py verify` ve `radar.py export` tek seferde çalıştırılarak birleşik karar paneli güncellenir.
