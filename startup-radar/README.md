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

---

## Yerel Web Uygulaması (Kişisel Komuta Merkezi)

Sıfır dış bağımlılıkla (`ThreadingHTTPServer`) çalışan 4 sayfalı yerel web uygulaması:

```powershell
cd startup-radar
python scripts/web_app.py --port 8080
```

Tarayıcıda `http://127.0.0.1:8080` adresini açar:

1. **🔍 Startup Araştır & Değerlendir (`/`)**:
   - Tek URL veya yapıştırılan pitch deck/metin üzerinden çok sayfalı paralel tarama + Flowsint pasif OSINT + otomatik form doldurma.
   - Her alanın yanında tıklanabilir kanıt rozeti (`🔗 Siteden`, `🛡️ OSINT`, `📁 Hafıza`, `🧮 Tahmin`, `✍️ Manuel`).
   - Canlı `CONSTRAINTS.md` Kalite Kapısı kontrolü, **Uzman Görüşü & 3 Adımlı İlerleme Yol Haritası** (`🟢 GO / 🟡 KOŞULLU GO / 🔴 NO-GO`), PoC ve Tüpraş Ventures (CVC) çift puanlama stüdyosu.
   - Tarayıcı yer işaretleri çubuğuna sürüklenebilen **Bookmarklet** ve **Antigravity Ajan Kuyruğuna Bırak** özelliği.
2. **🧭 Keşif & Aday Havuzu (`/kesif.html`)**:
   - **Toplu URL Tarama (Batch Scout)**: 5–30 startup web adresini arka planda paralel tarayıp ön-skor, CVC, OSINT ve iç portföy benzerleriyle sıralama.
   - **Endüstriyel Haber & Yatırım Radarı**: Açık kaynak RSS/Atom akışlarından endüstriyel teknoloji/yatırım haberlerini filtreleme.
   - **Antigravity Ajan Görev Kuyruğu (`data/kuyruk.json`)**: Web arayüzünden bırakılan derin araştırma görevlerini takip etme.
3. **🎯 Değerlendirilenler & Kıyaslama (`/radar.html`)**:
   - Karar durumu yönetimi (`Aday → İnceleniyor → Kısa Liste → Görüşme Önerildi → Elendi`), gelişmiş filtreleme (Alan, ATEX, Karar Durumu, Skor) ve çoklu sıralama (PoC, CVC, OSINT, Tarih, İsim).
   - Seçilen 2–5 startup için **7 Kriterli SVG Radar (Örümcek) Kıyaslama Grafiği**, yan yana matris, **Sürüm Geçmişi** ve **Komite Kıyaslama Paketi & PDF/Yazdır** çıktısı.
   - **Fincept Dual-Lens & Tüpraş Ventures (CVC)** görünümü ve **Tam Ekran Komite Sunum Modu**.
4. **📁 Geçmiş Portföy & Takip (`/takip.html`)**:
   - 60 şirketlik geçmiş değerlendirme hafızası (`portfoy.csv`), NDA/PoC sözleşme radarı, aksiyon panosu ve hızlı notlar.

### Güvenlik, Veri Bütünlüğü ve Testler

- **Gizlilik Duvarı**: `data/portfoy.csv` ve `data/kisisel_takip.json` yalnızca yerel eşleştirme için okunur; dış web/OSINT isteklerine asla eklenmez.
- **SSRF & CSRF Koruması**: Özel/loopback IP bloklaması (`guvenli_dis_url_mi` + `SafeRedirectHandler`), `Host`/`Origin` doğrulaması ve oturum bazlı `X-Radar-Token` koruması.
- **Atomik Kayıt & Günlük Yedekleme**: `radar.json` ve `kisisel_takip.json` kilitli (`RLock`) + `.tmp` atomik yazımla güncellenir; `data/yedek/` altında son 14 günün otomatik yedeği tutulur.

```powershell
# Birim ve güvenlik test paketini çalıştırma (gerçek data/ klasörünü kirletmez)
python -m unittest discover -s tests -v
```

