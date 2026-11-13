# Startup Radar – Kalite ve Güvenlik Kısıtları (`CONSTRAINTS.md`)

> Kaynak metodoloji: `addyosmani/agent-skills` (`constraint-driven-development`) & `obra/superpowers` (`verification-before-completion`).
> Bu dosyadaki kurallar `python scripts/radar.py verify` komutu ile mekanik olarak denetlenir. Hiçbir kayıt veya değişiklik bu çıtayı düşüremez.

## 1. Taban Kurallar (Floor – İstisnasız Her Zaman Geçerli)

1. **Gizlilik Duvarı (Sıfır İç Veri Sızıntısı):** Web aramalarında (`search_web`) veya dış HTTP sorgularında (`fetch.py`, `osint_enrich.py`) Tüpraş/Koç iç bilgileri (kişi adları, PoC bütçeleri, sözleşme aşamaları, ünite numaraları) **asla** yer alamaz.
2. **Sıfır Ek Maliyet & Sıfır Harici Bağımlılık:** Tüm yerel araçlar (`radar.py`, `fetch.py`, `osint_enrich.py`, `fincept_intel.py`) yalnızca Python 3.10+ standart kütüphanesiyle çalışmalıdır; ücretli API anahtarı veya `pip install` zorunluluğu eklenemez.
3. **Kurumsal Hafıza Tekilliği:** `data/portfoy.csv` içindeki mevcut şirketler silinemez veya azaltılamaz (minimum 58 kayıt).

## 2. Sayısal ve Mekanik Kalite Kapıları (`radar.py verify` ile Denetlenir)

| Boyut | Kural / Eşik Değeri | Denetleyen Komut | Çalışma Zamanı |
|---|---|---|---|
| **Şema Bütünlüğü** | Tüm `radar.json` kayıtlarında 12 zorunlu alan ve 7 kriter puanı (0–5) eksiksiz olmalı | `python scripts/radar.py verify` | Her `add` ve görev sonu |
| **Kaynak Kanıtı (Source-Driven)** | Kayıt başına **≥ 3 kaynak URL** ve en az **1 adet Tier-1** kaynak zorunlu | `python scripts/radar.py verify` | Her `add` ve görev sonu |
| **Referans Tiyatrosu Engeli** | Müşteri/bağımsız kaynaklı referans yoksa `referans_kanit` puanı **≤ 3** olmalı | `python scripts/radar.py verify` | Her `add` ve görev sonu |
| **ATEX Saha Kapısı** | Fiziksel saha donanımlarında (`robotik-drone`, `iiot-sensor`, `gomulu-edge`) ATEX `Yok` ise `saha_uygunlugu` **≤ 2** olmalı | `python scripts/radar.py verify` | Her `add` ve görev sonu |
| **Doubt-Driven (Şeytanın Avukatı)** | Skoru `>= 60` olan her kayıtta en az **2 açık soru (`acik_sorular`)** ve en az **1 kırmızı bayrak/dikkat notu** bulunmalı | `python scripts/radar.py verify` | Görev sonu |
| **Çıktı Senkronizasyonu** | Her radar kaydının güncel `raporlar/onepager/<slug>.md` dosyası ve güncel `raporlar/radar_panel.html` çıktısı mevcut olmalı | `python scripts/radar.py verify` | Görev sonu |
