# Startup Radar (Tüpraş Açık İnovasyon & Teknoloji İstihbarat Platformu)

Tüpraş rafinerilerine (İzmit, İzmir, Kırıkkale, Batman) uygun startup'ları güvenilir kaynaklardan tarayan, saha kriterlerine göre (ATEX/IECEx, On-Prem/Veri Güvenliği, Sektör Referansı, KoçDiligence uyumu) 100 üzerinden puanlayan, **Flowsint OSINT Varlık Grafiği**, **Fincept Finansal/CVC Analizi**, **One-Pager** ve **İnteraktif HTML Karar Paneli** üreten Antigravity uygulaması.

**Ek maliyet: 0 TL / 0 USD.** Yalnızca Antigravity'nin yerleşik araçlarını ve Python standart kütüphanesini kullanır; hiçbir ücretli API anahtarı veya `pip install` gerektirmez.

---

## Entegre Ajan Ekosistemi (`.agents/skills/`)

Projeye 5 açık kaynaklı ajan ve istihbarat mimarisi entegre edilmiştir:

| Yetenek (Skill) | Kaynak Proje | Startup Radar'daki Görevi |
|---|---|---|
| **`startup-radar`** | *Tüpraş Özel Çekirdek* | 10 odak alanında tarama, 7 kriterli (100p) saha puanlaması, 58 şirketlik kurumsal hafıza tekillik kontrolü, One-Pager ve HTML Karar Paneli üretimi |
| **`flowsint-osint`** | [`reconurge/flowsint`](https://github.com/reconurge/flowsint) + `ECC` | Pasif OSINT zenginleştirici (`scripts/osint_enrich.py`): Domain RDAP, canlı TLS/SSL, `crt.sh` alt alan adları, bulut sağlayıcı tespiti, **Mermaid Varlık Grafiği** ve **KoçDiligence / BT Port Ön-Kontrol Skoru** |
| **`fincept-intel`** | [`Fincept-Corporation/FinceptTerminal`](https://github.com/Fincept-Corporation/FinceptTerminal) | Finansal istihbarat (`scripts/fincept_intel.py`): **Tier-A/B/C Endüstriyel CVC Sendikasyonu** (Aramco, Shell, Equinor, Siemens, Yokogawa vb.), startup runway/iflas riski ve **Tüpraş 10–30K EUR PoC Bütçe / Gümrük TCO** simülasyonu |
| **`ecc-deep-research`** | [`affaan-m/ECC`](https://github.com/affaan-m/everything-claude-code) | Deep-tech girişimler için **USPTO / EPO patent doğrulaması**, üniversite spin-off akademik kanıt kontrolü ve 4 adımlı iteratif araştırma |
| **`addy-quality-gates`** | [`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills) | **Source-Driven** (her iddiaya Tier-1/2 kanıt), **Doubt-Driven** (her yüksek puanlı adaya "Şeytanın Avukatı" eleştirel incelemesi) ve **Constraint-Driven** (`CONSTRAINTS.md` mekanik denetimi) |
| **`superpowers-workflow`** | [`obra/superpowers`](https://github.com/obra/superpowers) | Çoklu startup/alan taramalarında paralel görev ayrıştırma (`dispatching-parallel-agents`) ve teslim öncesi zorunlu doğrulama (`verification-before-completion`) |

---

## Terminal (CLI) Komutları

```powershell
cd startup-radar

# 1. Mevcut portföy ve tekillik kontrolü
python scripts/radar.py portfoy --alan robotik-drone
python scripts/radar.py check "Firma Adı"

# 2. Yeni startup ekleme, listeleme, karşılaştırma ve One-Pager
python scripts/radar.py add data/gelen/firma.json
python scripts/radar.py list --min-skor 60
python scripts/radar.py compare "ANYbotics" "ExRobotics"
python scripts/radar.py onepager "ANYbotics"

# 3. Flowsint OSINT & KoçDiligence / BT Port Varlık Grafiği
python scripts/osint_enrich.py anybotics.com --ad "ANYbotics"
python scripts/osint_enrich.py --all

# 4. Fincept Finansal İstihbarat, CVC Sendikasyonu ve PoC TCO Analizi
python scripts/fincept_intel.py

# 5. Kalite Kapıları (CONSTRAINTS.md) Doğrulaması ve HTML/Excel Dışa Aktarım
python scripts/radar.py verify
python scripts/radar.py export
```
