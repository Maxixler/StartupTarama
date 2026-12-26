# 50+ Yeni Startup Keşif Benchmark & Çoklu-Ajan Doğrulama Raporu (2026-12-26)

> **Metodoloji:** Uygulamanın kendi keşif motoruyla bulunan **215 net-yeni aday** arasından seçilen **97 aday** (Round-1: 64, Round-2: 33), **6 paralel sektör-uzmanı ajan** (`Model: flash`) tarafından aktif 60 şirketlik `portfoy.csv`, 8 şirketli **Tüpraş Ventures** portföyü ve 29 şirketlik `radar.json` kayıtlarına karşı *Şeytanın Avukatı (Doubt-Driven)* gözüyle doğrulandı.

## 1. Özet & Önce/Sonra Motor Kalite Metrikleri

| Metrik | Önce (Ham Havuz) | Sonra (Ajan Doğrulamalı) |
|---|---:|---:|
| İncelenen Net-Yeni Aday (2 Tur) | — | **97** (215 keşfedilen içinden) |
| **Onaylanan Net-Yeni Startup** | 58 tamam / 48 yarım | **61** (`12` Öncelikli PoC, `13` Ventures/İzleme, `36` Vendor Alternatifi) |
| Elenen / Mükerrer Aday | — | **36** (35 eleme + 1 mevcut Ventures portföyü: `Syzygy Plasmonics`) |
| `ot-siber` Yanlış Yığılması | **50/58 (%86,2)** (`"ics"` alt-dize hatası!) | **5/61 (%8.2)** |
| Yarım Kalan (`alan: None`) Kayıt | **48** | **0** |
| Kapsanan Resmi Açık İnovasyon Alanı | 6/10 | **9/10** |

### Ajan Ekibi Bulgularıyla Uygulamada Yapılan Mühendislik Düzeltmeleri
1. **`"ics"` Alt-Dize Hatası Giderildi (`scripts/web_app.py`):** `analytics`, `robotics`, `ultrasonics`, `diagnostics`, `acoustics` içindeki `ics` parçası 50/58 adayı yanlışlıkla `ot-siber` yapıyordu. Yerine 10 resmi alanı kapsayan **kelime-sınırlı (`\b`) ağırlıklı sınıflandırıcı** ve **katalog önceliği** konuldu.
2. **Marka Öneki & Ventures Tekillik Koruması (`scripts/radar.py`, `scripts/kesif.py`):** `Ionix` ↔ `Ionix Advanced Technologies` önek eşleştirmesi ve **Tüpraş Ventures 8 şirketli portföy** kontrolü (`Syzygy Plasmonics` yakalandı) eklendi.
3. **PoC Dersleri & Kalibre Skorlama (`scripts/web_app.py`, `web/kesif.html`):** `PORTFOY_POC_DERSLERI` (`Aloxy`, `AEInnova`, `Eddyfi`, `UptimeAI`, `Archimetis`, `Co-One`, `Khenda`, `SAMP.AI`, `Ironloop`, `AtmosZero`, `Enurgen`) uzman görüşlerine işlendi; bulut SaaS cezaları ve TRL/ATEX kalibrasyonu eklendi; `kesif.html` artık her adayın **`PoC / Radar Farkı`** notunu gösteriyor.

---

## 2. Onaylanan 61 Net-Yeni Startup (9/10 Resmi Alan; `bilgi-ai`'de 3 bulut adayı elendi)

### Alan Dağılımı
**enerji-dekarb**: 19, **ndt-muayene**: 12, **iiot-sensor**: 6, **ot-siber**: 5, **endustriyel-ai**: 5, **goruntu-ai**: 5, **gomulu-edge**: 4, **robotik-drone**: 3, **dijital-ikiz-3d**: 2

| # | Startup | Alan | Karar | Skor | Olgunluk / ATEX | Mevcut PoC / Radar Kıyas Farkı |
|---:|---|---|---|---:|---|---|
| 1 | **TWTG** (Hollanda) | `iiot-sensor` | ONAY - ÖNCELİKLİ POC | **91** | PoC Hazır Scale-Up / ATEX Zone 1 | IECEx Zone 1 LoRaWAN ailesi Aloxy gateway'ini paylaşarak TCO düşürür; Tapa İzleme PoC ve Liora eksiklerini kapatır. |
| 2 | **TXOne Networks** (Tayvan) | `ot-siber` | ONAY - ÖNCELİKLİ POC | **90** | PoC Hazır Scale-Up / Gerekmez (DIN-Ray Endüstriyel) | Claroty/Ironloop pasif ağ görünürlüğünün ötesinde eski XP/7 HMI sanal yaması ve müteahhit USB taramasını %100 air-gapped çözerek benzersiz PoC sunar. |
| 3 | **Heaten** (Norveç) | `enerji-dekarb` | ONAY - ÖNCELİKLİ POC | **89** | Erken/Büyüme Startup / Endüstriyel Basınçlı Ekipman | AtmosZero 165-180°C elektrikli buhar fizibilitesine karşı 40-90°C atık ısıyı COP 2,5-4,0 ile 200°C buhara yükselterek elektrik OPEX yükünü kırar; fizibilite PoC önceliklidir. |
| 4 | **Artesis** (Türkiye) | `endustriyel-ai` | ONAY - ÖNCELİKLİ POC | **86** | PoC Hazır Scale-Up / Muaf (MCC Pano İçi) | Radar'daki Samotics'in yerli %100 on-prem MCC/ESA muadili; bulut ve gümrük engelsiz PoC'a hazır. |
| 5 | **Litmus Automation** (ABD) | `gomulu-edge` | ONAY - ÖNCELİKLİ POC | **86** | PoC Hazır Scale-Up / Gerekmez (OT Kabini) | 250+ PLC/DCS sürücüsü ve store-and-forward on-prem mimarisiyle Barbara yanında en hızlı OT veri toplama PoC'sidir. |
| 6 | **Osmoses** (ABD) | `enerji-dekarb` | ONAY - ÖNCELİKLİ POC | **86** | Erken/Büyüme Startup / Proses Gaz Modülü | Radar H2SITE Pd-membranına kıyasla düşük sıcaklıkta yakıt-gazı H2 geri kazanımı ve Via Separations sinerjisi sunar; Seed+ slipstream kartuş PoC bütçesine uyumludur. |
| 7 | **SeekOps** (ABD) | `robotik-drone` | ONAY - ÖNCELİKLİ POC | **86** | Erken/Büyüme Startup / Kendinden Emniyetli (Intrinsically Safe) | ATEX'siz Percepto/Alerion'dan üstün olarak IS TDLAS ile flare/tankta on-prem metan ölçer; 15-30K EUR PoC'a uygundur. |
| 8 | **UniSieve** (İsviçre) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **85** | Erken/Büyüme Startup / ATEX Proses Akışı | Emerald LP destekli $8.5M Seed+ aşamasında, Via Separations ve H2SITE yanında olefin/H2 ayırmada ideal CVC adayıdır. |
| 9 | **Aether Fuels** (Küresel) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **84** | Erken/Büyüme Startup / Teyit edilmedi | Syzygy Plasmonics e-SAF tezini endüstriyel atık gaz/biyometan bazlı FT prosesi ve SIA offtake ile tamamlar; $15M Series A Ventures için uygundur. |
| 10 | **Permasense** (Birleşik Krallık) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **84** | Olgun Vendor / OEM / ATEX Zone 0/1 | Sensorlink ve Eddyfi microPIMS'in 600°C Zone 0/1 standardıdır; Emerson bünyesinde olgun OEM olup PoC bütçesini aşar. |
| 11 | **Verdox** (ABD) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **84** | PoC Hazır Scale-Up / Endüstriyel Modül | Ventures portföyündeki Aqualung membran CCUS aksine buharsız elektrokimyasal yakalama sunar; TRL 7-8 ve $100M ölçeği nedeniyle 30K€ PoC yerine CVC/FEED takibine uygundur. |
| 12 | **Ketos** (ABD) | `iiot-sensor` | ONAY - ÖNCELİKLİ POC | **83** | Erken/Büyüme Startup / Muaf (Numune Hattı) | ZwitterCo/Waterwhelm arıtma odağına karşı soğutma ve deşarjda ağır metali 10-30K EUR HaaS PoC bütçesinde otomatik izler. |
| 13 | **OXCCU** (Birleşik Krallık) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **83** | Erken/Büyüme Startup / Pilot / Demo Reaktör | Syzygy Plasmonics portföy sinerjisiyle RWGS adımını atlayan tek basamaklı e-SAF katalizörü sunar; $23M Series A aşaması Ventures CVC tezine uygundur. |
| 14 | **Talcyon** (Singapur) | `ndt-muayene` | ONAY - ÖNCELİKLİ POC | **83** | Erken/Büyüme Startup / Muaf / Duruş Muayene | Eddyfi/Sensorlink boru UT odağından farklı olarak duruşta eşanjör tüp demetlerini 10 sn/tüpte lokal APR ile tarar ve 10-30K EUR PoC bütçesine sığar. |
| 15 | **Carbon Clean** (Birleşik Krallık) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **82** | PoC Hazır Scale-Up / ATEX Proses Skidi | Aqualung membran CCUS yanında TRL 9 modüler CycloneCC amin skidiyle ayak izini %50 küçültür; $195M değerleme CVC dışı ticari tedarikçidir. |
| 16 | **Invert Robotics** (Hollanda) | `robotik-drone` | ONAY - ÖNCELİKLİ POC | **82** | Erken/Büyüme Startup / ATEX Zone 2 | Manyetik/ATEX'i teyitsiz Gecko'dan farklı vakumla paslanmaz çeliğe tırmanır (Zone 2); AB'den hızlı PoC adayıdır. |
| 17 | **Nozomi Networks** (ABD) | `ot-siber` | ONAY - VENDOR ALTERNATİFİ | **82** | Olgun Vendor / OEM / Gerekmez (Pasif SPAN) | Claroty ve Dragos gibi %100 pasif/on-prem olgun vendor; 10-30K EUR PoC yerine ihale alternatifi. |
| 18 | **Crosser** (İsveç) | `gomulu-edge` | ONAY - VENTURES / İZLEME | **81** | Erken/Büyüme Startup / Gerekmez (Edge Yazılım) | Series A+ aşamasında hafif on-prem edge akışı sağlar; Barbara'ya kıyasla daha çevik CVC/PoC adayıdır. |
| 19 | **viAct** (Singapur) | `goruntu-ai` | ONAY - ÖNCELİKLİ POC | **81** | Erken/Büyüme Startup / ATEX Ex-Kamera Uyumlu | Khenda (Vision MES) ve Grandperspective'den ayrılarak duruşta kapalı alan giriş/sıcak iş İSG'sini Ex-kamera uyumlu on-prem edge kutuda 10-30K EUR'ya çözer. |
| 20 | **Dexon Technology** (Hollanda) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **80** | Olgun Vendor / OEM / ATEX Zone 1 | Arix/Gecko'nun erişemediği 180° fırın serpantinlerini Zone 1 akıllı pig ile tarar; duruş servis bütçesi 30K EUR üstündedir. |
| 21 | **Advenica** (İsveç) | `ot-siber` | ONAY - VENDOR ALTERNATİFİ | **79** | Olgun Vendor / OEM / Gerekmez (Veri Merkezi / DMZ) | Claroty/Dragos üstüne fiziksel tek yönlü OT-IT veri diyodu sağlar; olgun halka açık donanım vendorı. |
| 22 | **INERATEC** (Almanya) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **79** | PoC Hazır Scale-Up / ATEX Kimyasal Modül | Emerald LP yatırımlı modüler FT e-SAF teknolojisi Syzygy ve Cyclize'ı tamamlar; yüksek CapEx nedeniyle CVC/izleme adayıdır. |
| 23 | **Sunfire** (Almanya) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **79** | Olgun Vendor / OEM / ATEX Hidrojen Ünitesi | Verdagy yatırımımıza paralel Neste rafineri referanslı TRL 9 SOEC atık buhar entegrasyonu sunar; $550M aşaması nedeniyle CVC değil büyük ölçek tedarikçidir. |
| 24 | **Dispel** (ABD) | `ot-siber` | ONAY - ÖNCELİKLİ POC | **78** | Erken/Büyüme Startup / Gerekmez (Yazılım/DMZ) | Claroty/Ironloop'ta olmayan duruş dönemi OEM erişimini DMZ jump-host ile çözer; bulutsuz kontrol teyidi şart. |
| 25 | **Guided Ultrasonics (GUL)** (Birleşik Krallık) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **78** | Olgun Vendor / OEM / ATEX Zone 2 | CorrosionRADAR ve Wi-Corr'dan farklı uzun yalıtımlı boruyu Zone 2 kılavuzlu dalgayla tarar; 1999 olgun OEM alternatifidir. |
| 26 | **Saltworks Technologies** (Kanada) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **78** | PoC Hazır Scale-Up / Muaf (Arıtma Tesisi) | Düşük uygunluklu Waterwhelm FO boşluğunu TRL 9 EDR/ZLD ile doldurur ve Radar ZwitterCo sonrası yüksek tuzlu blöf arıtımı için güçlü tedarikçidir. |
| 27 | **AcousticEye** (İsrail) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **77** | Olgun Vendor / OEM / Muaf / Duruş Muayene | Eddyfi'ye kıyasla U-tipi/kanatlı eşanjörlerde lokal APR+Eddy Current avantajı sunsa da Series C olgunluğu nedeniyle Talcyon yanında vendor alternatifi kalır. |
| 28 | **Actility** (Fransa) | `gomulu-edge` | ONAY - VENDOR ALTERNATİFİ | **77** | Olgun Vendor / OEM / ATEX Zone 1 (Abeeway Donanım) | Abeeway Zone 1 rozet ve on-prem LoRaWAN çekirdeği sunar; Aloxy/RotIoT altyapısını birleştirebilir ama TCO yüksektir. |
| 29 | **LanzaJet** (ABD) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **77** | PoC Hazır Scale-Up / Rafineri Ünite Lisansı | Ventures'taki Syzygy e-SAF tezine karşılık TRL 9 ticari AtJ lisansıdır; $300M ölçeğiyle ünite lisanslama alternatifidir. |
| 30 | **TrendMiner** (Belçika) | `endustriyel-ai` | ONAY - VENDOR ALTERNATİFİ | **77** | Olgun Vendor / OEM / Gerekmez (Yazılım) | On-prem uyumlu ancak ABB bünyesinde olgun vendor; Seeq ve Archimetis PoC'una kurumsal alternatif. |
| 31 | **Quest Integrity** (ABD) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **76** | Olgun Vendor / OEM / ATEX Zone 1 | Arix/Gecko'nun görmediği fırın borusu koklaşmasını Zone 1 FTIS ile ölçer; Team Inc. yapısıyla Dexon'a rakiptir. |
| 32 | **Radiflow** (İsrail) | `ot-siber` | ONAY - VENDOR ALTERNATİFİ | **76** | PoC Hazır Scale-Up / Gerekmez (Pasif Ağ) | Claroty ve Dragos ile örtüşen pasif OT IDS; Ironloop uyum pilotu varken yalnızca vendor alternatifi. |
| 33 | **CarbonChain** (Birleşik Krallık) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **75** | Erken/Büyüme Startup / Gerekmez (Yazılım) | Saatlik Kapsam 2 odaklı Voltfox aksine rafineri/kargoda CBAM izler; fiziksel dekarbonizasyon sağlamadığı için yazılım alternatifidir. |
| 34 | **Gradiant** (ABD) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **75** | Olgun Vendor / OEM / ATEX Opsiyonlu Ünite | Waterwhelm elenirken ZwitterCo yağlı atıksuda drop-in PoC sunar; $415M'lık Gradiant büyük ZLD ihaleleri için kurumsal tedarikçi alternatifidir. |
| 35 | **Prevu3D** (Kanada) | `dijital-ikiz-3d` | ONAY - VENTURES / İZLEME | **75** | Erken/Büyüme Startup / Gerekmez (Yazılım) | SAMP.AI'nın P&ID etiketlemesinden farklı olarak lokal masaüstünde offline 3B mesh kesip ekipman değişim/vinç simülasyonu yaparak duruş mühendisliğini tamamlar. |
| 36 | **Sensoteq** (Birleşik Krallık) | `iiot-sensor` | ONAY - VENTURES / İZLEME | **75** | PoC Hazır Scale-Up / ATEX Zone 0/1 | ATEX Zone 0/1 kablosuz titreşim ve Growth aşaması güçlü; Analytix bulut yerine yerel Modbus/OPC ile AEInnova'ya rakip. |
| 37 | **Dimensional Energy** (ABD) | `enerji-dekarb` | ONAY - VENTURES / İZLEME | **74** | Erken/Büyüme Startup / Endüstriyel Reaktör | Syzygy Plasmonics ve Cyclize hattına benzer CO2-SAF sentezi yapar; TRL 7-8 RWGS+FT yüksek elektrik/H2 maliyeti nedeniyle yalnızca izleme uygundur. |
| 38 | **ION Clean Energy** (ABD) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **74** | PoC Hazır Scale-Up / Endüstriyel Kimyasal Proses | Aqualung membranı yerine düşük buharlı ICE-31 çözücüsü sunar; ancak baca gazı kule yatırımı gerektirdiğinden büyük ölçek alternatifidir. |
| 39 | **Quartic.ai** (ABD) | `endustriyel-ai` | ONAY - VENTURES / İZLEME | **74** | Erken/Büyüme Startup / Gerekmez (Yazılım) | Historian+LIMS'i ISA-88/95 ile sorgulatarak Seeq/Archimetis'i tamamlar; air-gap LLM teyidiyle izlenmeli. |
| 40 | **Sonomatic** (Birleşik Krallık) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **74** | Olgun Vendor / OEM / ATEX Zone 2 | Gecko Robotics ve Arix gibi Zone 2 PAUT/TOFD yapar; 1986 çıkışlı olgun servis firmasıdır, dijital ikizi zayıftır. |
| 41 | **TubeMaster** (ABD) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **74** | Olgun Vendor / OEM / ATEX Zone 2 | Eddyfi/Gecko'nun kapsamadığı H2 reformer katalizör tüplerinde ATEX Zone 2 lazer/ECT muayenesi sunar; niş duruş servis tedarikçisidir. |
| 42 | **Wipelot** (Türkiye) | `iiot-sensor` | ONAY - VENDOR ALTERNATİFİ | **74** | PoC Hazır Scale-Up / ATEX Muhafaza Opsiyonlu | Yerli/on-prem UWB RTLS gümrüksüz hızlı PoC sağlar; ancak ATEX muhafaza yerine gerçek Zone 1/2 sertifikası teyit edilmelidir. |
| 43 | **Kraftblock** (Almanya) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **73** | Erken/Büyüme Startup / Endüstriyel Konteyner | Electrified Thermal ve Rondo Energy karşısında fırın/flare yüksek sıcaklık atık ısı geri kazanımıyla ayrışan TRL 9 modüler tedarikçi alternatifidir. |
| 44 | **Proxxi** (Kanada) | `gomulu-edge` | ONAY - VENTURES / İZLEME | **72** | Erken/Büyüme Startup / Muaf (Elektrik Bakım) | RotIoT akıllı kilidini şalt sahasında temassız yüksek gerilim algılayan bileklikle tamamlar; ancak non-ATEX ve gümrük/on-prem paneli doğrulanmalıdır. |
| 45 | **Svante** (Kanada) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **72** | Olgun Vendor / OEM / Endüstriyel Proses Ünitesi | Ventures'taki Aqualung ile CCUS'ta çakışır ve $500M aşamasıyla CVC dışıdır; büyük SMR/FCC ihalelerinde kıyas tedarikçisidir. |
| 46 | **Visionify** (ABD) | `goruntu-ai` | ONAY - VENDOR ALTERNATİFİ | **72** | Erken/Büyüme Startup / Muaf (Mevcut RTSP CCTV) | Air-gapped RTSP İSG sunar; ancak Koç yatırımı Khenda Vision ve onaylı Grandperspective ile örtüşür. |
| 47 | **Scylla** (ABD) | `goruntu-ai` | ONAY - VENDOR ALTERNATİFİ | **71** | Erken/Büyüme Startup / Muaf (Termal/Optik CCTV) | Khenda/Grandperspective'den farklı olarak %100 on-prem VMS üzerinde çevre ihlali ve erken yangın yakalar; proses dışı güvenlik odağıyla ikincildir. |
| 48 | **NavVis** (Almanya) | `dijital-ikiz-3d` | ONAY - VENDOR ALTERNATİFİ | **69** | PoC Hazır Scale-Up / Muaf (Soğuk Saha / Gaz Ölçümlü Tarama) | Offline Desktop Processing ile SAMP.AI'ın AWS engelini aşar; ancak Ex-proof değil, sadece soğuk sahada Render-a/Samp alternatifi. |
| 49 | **Beyond Limits** (ABD) | `endustriyel-ai` | ONAY - VENDOR ALTERNATİFİ | **68** | PoC Hazır Scale-Up / Gerekmez (Yazılım) | %100 on-prem rafineri AI güçlü ama 10-30K EUR PoC için ağır; Imubit ve Geminus'a vendor alternatifi. |
| 50 | **Enapter** (Almanya) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **68** | Olgun Vendor / OEM / CE / ATEX Entegrasyon | Ventures şirketleri Verdagy ve Ionomr ile aynı AEM/elektrolizör alanındadır; kW-MW modüler pilotlar için halka açık tedarikçi alternatifi olarak değerlendirilebilir. |
| 51 | **Intenseye** (Türkiye) | `goruntu-ai` | ONAY - VENDOR ALTERNATİFİ | **68** | PoC Hazır Scale-Up / Muaf (Mevcut Kamera Ağı) | Yerli/olgun ölçek ama hibrit bulut bağımlılığı ve Khenda Vision/Grandperspective örtüşmesi nedeniyle ikinci plandadır. |
| 52 | **ScoutDI** (Norveç) | `robotik-drone` | ONAY - VENDOR ALTERNATİFİ | **67** | Erken/Büyüme Startup / Muaf (Kapalı Alan) | Kablolu sınırsız uçuşuyla Flyability Elios 3 pil kısıtını aşsa da ATEX Zone 1/2 sertifikası olmaması ve kablo takılma riski nedeniyle ikincil alternatiftir. |
| 53 | **BeanAir** (Almanya) | `iiot-sensor` | ONAY - VENDOR ALTERNATİFİ | **66** | Olgun Vendor / OEM / ATEX Zone 2 | Aloxy/AEInnova Zone 0-1 kapsamının aksine yalnızca Zone 2 sunsa da %100 on-prem OPC UA ile tank oturması izlemede niş alternatiftir. |
| 54 | **Dolphitech** (Norveç) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **66** | Erken/Büyüme Startup / Muaf / Saha Dışı | Eddyfi/UT Radar'dan farklı FRP ve metalde 3B C-scan üretir; ATEX'siz el cihazı yalnızca duruşta ek araçtır. |
| 55 | **Kuva Systems** (ABD) | `goruntu-ai` | ONAY - VENDOR ALTERNATİFİ | **65** | Erken/Büyüme Startup / Class I Div 2 / ATEX Zone 2 | On-prem onaylı Grandperspective ve Radardaki Sensia/Distran varken yalnızca Zone 2 kalması ve alarm akışı bulut riski nedeniyle ikincil alternatiftir. |
| 56 | **Canvass AI** (Kanada) | `endustriyel-ai` | ONAY - VENTURES / İZLEME | **64** | Erken/Büyüme Startup / Gerekmez (Yazılım) | Imubit ve Archimetis varken yardımcı işletmelerde niş; özel VPC yerine tam air-gap teyidiyle izlenmeli. |
| 57 | **Nanoprecise Sci Corp** (Kanada) | `iiot-sensor` | ONAY - VENDOR ALTERNATİFİ | **62** | PoC Hazır Scale-Up / ATEX Zone 1 | Zone 0/1 6'lı sensör güçlü; ancak eSIM/bulut varsayılanı ve maliyeti nedeniyle yalnızca on-prem şartlı AEInnova/TWTG alternatifidir. |
| 58 | **Tribosonics** (Birleşik Krallık) | `ndt-muayene` | ONAY - VENTURES / İZLEME | **62** | PoC Hazır Scale-Up / Muaf / Ekipman İçi | Eddyfi/Mistras'tan farklı döner ekipman yağ/aşınma izler; invaziv montaj ve belirsiz rafineri ATEX'i PoC'u zorlaştırır. |
| 59 | **Diakont** (ABD) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **60** | Olgun Vendor / OEM / ATEX Zone 1 | Dolu tankta çalışan Zone 0 Square Robot'un aksine boşaltma ister; 1990 ABD donanımı gümrük/PoC riski taşır. |
| 60 | **MapperX** (Türkiye) | `enerji-dekarb` | ONAY - VENDOR ALTERNATİFİ | **55** | Erken/Büyüme Startup / Gerekmez (GES) | Enurgen'e ek yerli/on-prem Türkçe PV termal arıza haritalar; rafineri dışı kaldığından yalnızca Entek için yedektir. |
| 61 | **Innerspec Technologies** (ABD) | `ndt-muayene` | ONAY - VENDOR ALTERNATİFİ | **52** | Olgun Vendor / OEM / Muaf / Saha Dışı | Sensorlink ve Voliro ile örtüşen jelsiz EMAT sunar; ATEX'siz 1998 ABD cihazı canlı ünitede izin engeline takılır. |

---

## 3. Elenen / Mükerrer Adaylar ve Gerekçeleri (36 Kayıt)

| Startup | Alan | Karar | Skor | Eleme / Mükerrerlik Gerekçesi |
|---|---|---|---:|---|
| **Kyoto Group** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 60 | Electrified Thermal, Rondo Energy ve AtmosZero tüm buhar bandını kapsar; erimiş tuz donma/korozyon riski ek karmaşıklık yaratır. |
| **Hysata** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 58 | Ventures'taki Verdagy ile birebir çakışır; $154M aşaması CVC'ye geç, TRL 7-8 yığını H2SITE off-gas uyumu sunmaz. |
| **Climeon** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 57 | Halka açık olması Ventures'ı dışlar; 80-120°C ORC elektrik üretimi düşük verimle AtmosZero ısı pompasının gerisinde kalır. |
| **Liquid Wind** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 55 | Üçüncü parti OEM'lerle 100 kt/yıl e-metanol geliştiricisidir; IP hendeği zayıftır, Syzygy SAF ve Verdagy ile örtüşmez. |
| **Antora Energy** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 54 | Ventures Electrified Thermal ve Radar Rondo Energy ile birebir çakışır; $230M değerleme CVC için geçtir ve TPV rafineri buharında ek avantaj sağlamaz. |
| **Terra Inspectioneering** | `robotik-drone` | ELE / DÜŞÜK UYGUNLUK | 54 | ATEX sertifikası yok; kapalı alan UT drone kapsamı mevcut Flyability Elios 3 PoC'si ve Radardaki Voliro ile doğrudan çakışıyor. |
| **Electric Hydrogen (EH2)** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 54 | Ventures'taki Verdagy ve Ionomr ile çakışır; 100 MW asgari ölçeği ve $600M değerlemesi PoC ile CVC'yi aşar. |
| **Protex AI** | `goruntu-ai` | ELE / DÜŞÜK UYGUNLUK | 52 | Edge kutusu varsayılan olarak bulut panoya klip aktarır; Khenda Vision ve Grandperspective varken gereksizdir. |
| **Verve Industrial** | `ot-siber` | ELE / DÜŞÜK UYGUNLUK | 52 | Rockwell OEM ve aktif PLC sorgusu pasif SPAN kuralına aykırı; aktif Ironloop pilotuyla çakışıyor. |
| **Twelve** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 52 | Syzygy Plasmonics ve Verdagy ekseniyle çakışır; $645M geç aşama değerlemesi CVC dışıdır, dev elektrik/CapEx yükü 30K€ PoC ve yakın dönem rafineri entegrasyonunu eler. |
| **Cintoo** | `dijital-ikiz-3d` | ELE / DÜŞÜK UYGUNLUK | 51 | Bulut-öncelikli nokta bulutu/BIM aracı; halihazırda NDA aşamasındaki SAMP.AI'nın otomatik P&ID/CMMS etiket eşleştirme yeteneğini sunamıyor. |
| **Voxel** | `goruntu-ai` | ELE / DÜŞÜK UYGUNLUK | 50 | Air-gapped çalışsa da lojistik odaklı; rafineri İSG ve optikte Khenda Vision, Grandperspective ve Akrofor yeterlidir. |
| **SINAI Technologies** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 50 | Voltfox benzeri salt yazılım katmanında MACC planlaması yapar; rafineri saha prosesi veya Ventures donanım teziyle örtüşmez. |
| **Petasense** | `iiot-sensor` | ELE / DÜŞÜK UYGUNLUK | 49 | GCP bulut ve Wi-Fi odaklı, Zone 1 yok; Aloxy ve AEInnova varken on-prem/ATEX şartını karşılamaz. |
| **Chooch** | `goruntu-ai` | ELE / DÜŞÜK UYGUNLUK | 48 | Genel amaçlı CV sunuyor; rafineride Khenda Vision, Akrofor ve ATEX Sensia varken net ek değer üretmez. |
| **Augury** | `endustriyel-ai` | ELE / DÜŞÜK UYGUNLUK | 48 | 365M$ bulut ağırlıklı platform PoC bütçesini aşar; Samotics/Artesis MCC'den çözerken sahada ATEX sensör ister. |
| **Celona** | `gomulu-edge` | ELE / DÜŞÜK UYGUNLUK | 48 | Radyoları doğal ATEX Zone 1 değil, BTK spektrum ve yüksek CAPEX bariyeri 10-30K EUR PoC çerçevesini aşıyor. |
| **Paebbl** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 46 | TRL 7 mineralizasyonla beton katkısı üretir; yakalanmış CO2 gerektirir ve Aqualung/rafineri akışlarıyla çekirdek sinerji kurmaz. |
| **Cognite** | `endustriyel-ai` | ELE / DÜŞÜK UYGUNLUK | 45 | On-prem veri çekiciye rağmen çekirdek Data Fusion bulutta (DeepIQ/UptimeAI engeli); PoC bütçesini aşar. |
| **VEERUM** | `dijital-ikiz-3d` | ELE / DÜŞÜK UYGUNLUK | 45 | 3B tarama, SAP ve PI verisini kurumsal bulutta toplayan mimarisi air-gapped kuralına takılıyor ve SAMP.AI ile çakışıyor. |
| **Everactive** | `iiot-sensor` | ELE / DÜŞÜK UYGUNLUK | 44 | Pilsiz kondenstop izlemede AEInnova'ya benzer; fakat yalnızca C1D2 (ATEX'siz) ve Evercloud bağımlılığı nedeniyle elenir. |
| **Poka** | `bilgi-ai` | ELE / DÜŞÜK UYGUNLUK | 44 | IFS ekosistemli bulut SaaS video/SOP aracı; air-gap uyumsuz ve Knowron/contextere gibi RAG derinliği yok. |
| **Sensat** | `dijital-ikiz-3d` | ELE / DÜŞÜK UYGUNLUK | 43 | Bulut-only CBS/altyapı ikizi; rafineri ünite/P&ID ihtiyacına hitap etmeyip SAMP.AI ve Render-a yanında gereksiz kalıyor. |
| **LongPath Technologies** | `iiot-sensor` | ELE / DÜŞÜK UYGUNLUK | 42 | Bulut SaaS lazer kulesi yüksek TCO yaratır; on-prem ATEX Sensia, QLM ve Distran rafineriye daha uygundur. |
| **Aquant** | `bilgi-ai` | ELE / DÜŞÜK UYGUNLUK | 42 | İzole bulut kiracılı SaaS (UptimeAI engeli); on-prem MakinaRocks ve Knowron karşısında elenmeli. |
| **Sitemark** | `robotik-drone` | ELE / DÜŞÜK UYGUNLUK | 42 | Bulut-bağımlı GES SaaS platformu; halihazırda başarılı Enurgen PoC'si varken rafineri sahasına değer katmıyor. |
| **Clir Renewables** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 38 | Bulut RES/GES odağı air-gap şartına aykırı; portföydeki Enurgen GES PoC'u yanında gereksiz. |
| **Project Canary** | `iiot-sensor` | ELE / DÜŞÜK UYGUNLUK | 38 | ATEX Zone 1/2 yerine yalnızca Div 2 ve bulut platformuna bağımlı; Grandperspective, Sensia ve Distran yanında rafineri şartlarını karşılamıyor. |
| **Glean** | `bilgi-ai` | ELE / DÜŞÜK UYGUNLUK | 35 | 615M$ bulut VPC kurumsal arama aracı; air-gap şartına uymaz ve MakinaRocks gibi rafineri odaklı değil. |
| **Raptor Maps** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 32 | Enurgen PoC'u karşısında maliyetli ABD bulut PV SaaS'ıdır; air-gapped BT ve rafineri kapsamına uymaz. |
| **Above Surveying** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 30 | Başarılı Enurgen PoC'u varken rafineri/ATEX değeri olmayan İngiliz bulut GES SaaS'ı tamamen mükerrerdir. |
| **Zeitview** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 28 | Enurgen ile çakışan bulut GES/RES platformudur; air-gapped rafineri ağına ve ATEX sahasına uygun değildir. |
| **Aerones** | `robotik-drone` | ELE / DÜŞÜK UYGUNLUK | 24 | ANYbotics/ExRobotics rafineri kapsamıyla ilgisiz, sadece rüzgar türbini kanadı onaran bir RES robotudur. |
| **Amphiform** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 22 | SAF üreticisi değil veri merkezi/savunma amaçlı TRL 3-4 metanol yakıt hücresi geliştiricisidir; Ionomr ile kısmi malzeme teması dışında rafineri uyumu yoktur. |
| **BiofuelCircle** | `enerji-dekarb` | ELE / DÜŞÜK UYGUNLUK | 18 | SAF teknolojisi olmayıp Hindistan kırsal tarımsal biyokütle B2B pazaryeridir; rafineri prosesi, Net Zero dönüşümü veya PoC kapsamıyla ilişkisi yoktur. |
| **Syzygy Plasmonics** | `enerji-dekarb` | MEVCUT VENTURES PORTFÖYÜ | 85 | Zaten Tüpraş Ventures portföyünde yer almaktadır; yeni keşif değil mevcut yatırım follow-on ve rafineri içi pilot koordinasyonu kapsamında ele alınmalıdır. |
