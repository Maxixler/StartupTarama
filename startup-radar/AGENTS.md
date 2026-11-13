# Startup Radar – Çalışma Alanı Kuralları

Bu klasör Tüpraş Açık İnovasyon ekibi için startup tarama, OSINT, finansal istihbarat ve derin inceleme botudur.

- **Ana Yetenek (`startup-radar`):** `.agents/skills/startup-radar/SKILL.md`
- **Entegre Uzman Yetenekler (`.agents/skills/`):**
  1. `flowsint-osint` (`reconurge/flowsint` + `ECC/osint-investigation`): Pasif OSINT, kurumsal varlık grafiği ve KoçDiligence / BT Port siber güvenlik ön-kontrolü (`python scripts/osint_enrich.py`).
  2. `fincept-intel` (`Fincept-Corporation/FinceptTerminal` + `ECC/market-research`): Endüstriyel CVC sendikasyon analizi, startup runway/iflas riski ve Tüpraş 10–30K EUR PoC bütçe/gümrük TCO analizi (`python scripts/fincept_intel.py`).
  3. `ecc-deep-research` (`affaan-m/ECC`): Deep-tech patent (USPTO/EPO), akademik spin-off ve çok kaynaklı iteratif TRL doğrulaması.
  4. `addy-quality-gates` (`addyosmani/agent-skills`): Source-Driven (Tier-1/2 kanıt), Doubt-Driven ("Şeytanın Avukatı" eleştirel inceleme) ve Constraint-Driven (`CONSTRAINTS.md` mekanik denetimi).
  5. `superpowers-workflow` (`obra/superpowers`): Paralel ajan görev dağılımı ve tamamlama öncesi doğrulama (`python scripts/radar.py verify`).
- **Kalite Kısıtları:** Değişiklik veya veri ekleme sonrası `CONSTRAINTS.md` kurallarını doğrulamak için `python scripts/radar.py verify` çalıştırılmalıdır. Bu dosyadaki eşikler düşürülemez.
- **Gizlilik Duvarı:** `data/portfoy.csv` ve `.agents/skills/startup-radar/references/tupras_profil.md` dahilidir; içerikleri web aramalarına asla yazılmaz.
- **Doğruluk:** Bilgi uydurma; bulunamayan her şey `"Teyit edilmedi"` olarak yazılır.
- **Yanıt dili:** Türkçe (teknik terimler İngilizce kalabilir).
