# StartupTarama Çalışma Alanı – Startup Radar

Bu çalışma alanında Tüpraş Açık İnovasyon ekibi için geliştirilen **Startup Radar** tarama, OSINT, finansal istihbarat ve derin inceleme botu yer alır.

- **Ana uygulama dizini:** `startup-radar/`
- **Kalite ve güvenlik sözleşmesi:** `startup-radar/CONSTRAINTS.md` (`python startup-radar/scripts/radar.py verify` ile denetlenir)
- **Yetenekler (`startup-radar/.agents/skills/`):**
  - `startup-radar`: Ana tarama, puanlama ve one-pager motoru
  - `flowsint-osint`: Flowsint tabanlı pasif OSINT, Mermaid varlık grafiği ve KoçDiligence / BT Port ön-kontrolü (`scripts/osint_enrich.py`)
  - `fincept-intel`: FinceptTerminal tabanlı CVC sendikasyon, finansal runway ve PoC bütçe/TCO analizi (`scripts/fincept_intel.py`)
  - `ecc-deep-research`: ECC tabanlı deep-tech patent (USPTO/EPO) ve çok kaynaklı TRL doğrulaması
  - `addy-quality-gates`: Addy Osmani Source-Driven, Doubt-Driven (Şeytanın Avukatı) ve Constraint-Driven kalite kapıları
  - `superpowers-workflow`: Obra Superpowers paralel tarama ve kanıt öncelikli tamamlama disiplini
- **Kurallar ve gizlilik:** `startup-radar/AGENTS.md` dosyasındaki kurallara (özellikle iç Tüpraş/Koç verilerinin dış web aramalarına asla yazılmaması kuralına) her zaman uyulmalıdır.
