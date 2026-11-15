# Voliro – Startup One-Pager

**Skor: 82.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://voliro.com
- **Ülke / kuruluş:** İsviçre / 2019
- **Çalışan:** 40-70  |  **Tip:** Startup / Scale-up (ETH Zürich Spin-off)
- **Alan:** robotik-drone – 360° Eğilebilir Rotorlu Temaslı NDT (UT / PEC / EMAT) Muayene Dronu
- **TRL:** TRL 9

## Ne yapıyor?

ETH Zürich Autonomous Systems Lab spin-off'u olan Voliro, patentli 360° eğilebilir rotor mimarisiyle yüksek rafineri bacalarına, depolama tanklarına ve boru köprülerine fiziksel temas kurarak ultrasonik kalınlık (UT), darbeli girdap akımı (PEC - yalıtım altı CUI) ve 260°C sıcak yüzey NDT ölçümü yapan Voliro T dronunu üretir.

## Tüpraş için kullanım alanı

- İzmit, İzmir ve Kırıkkale rafinerilerinde yüksek baca (flare/stack), kolon ve depolama tanklarında iskele veya iple erişim olmadan UT et kalınlığı ve boya/kaplama DFT ölçümü
- PEC (Pulsed Eddy Current) başlığı ile yalıtımı sökmeden yüksekteki boru hatlarında CUI (yalıtım altı korozyon) taraması
- 260°C'ye kadar sıcak yüzeylerde üniteyi durdurmadan çalışma sırasında NDT kalınlık kontrolü

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Yüksekte iskele kurmadan UT, EMAT ve yalıtım üstünden PEC (CUI) ölçümü yapabilmesi Tüpraş Muayene ekibi için doğrudan yüksek ROI sağlar. |
| Referans & kanıt | 20 | 4 | Mistras, Acuren ve Terra Drone gibi küresel rafineri NDT servis devleri tarafından ticari olarak kullanılmaktadır. |
| Saha uygunluğu (ATEX vb.) | 15 | 2 | 260°C sıcak yüzey ölçümü ve rüzgar direnci çok güçlüdür; ancak uçan drone olduğu için ATEX Zone 1 sertifikası yoktur (sıcak iş izni gerekir). |
| Mimari & veri güvenliği | 15 | 4 | Uçuş ve A-scan NDT verileri yerel tablette çevrimdışı tutulabilir. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, ticari abonelikle sahada çalışan olgun ürün. |
| Şirket sağlığı & vaat | 10 | 5 | 23M USD Series A fonlaması ve ETH Zürich patentleriyle finansal ve teknik olarak çok güçlüdür. |
| Ticari uygulanabilirlik | 10 | 4 | Doğrudan drone satın almak yerine 1 haftalık tank/baca NDT PoC hizmeti olarak 15-25K EUR bütçeyle hemen denenebilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Yok – ATEX sertifikası yok (gaz ölçüm/sniffer sensörü taşıyabilir; sıcak iş izni veya duruş/tank dışı güvenli pencere prosedürüyle kullanılır)
- **IP / sıcaklık:** IP54 gövde, NDT probları -20°C .. +260°C sıcak yüzey temaslı
- **Haberleşme:** Yerel şifreli RF kontrol linki, çevrimdışı tablet/SD kart kayıt (bulut zorunluluğu yok)
- **Deployment:** On-prem / Saha tableti üzerinde yerel kayıt ve çevrimdışı NDT raporlama (bulut senkronizasyonu kapatılabilir)  |  **Veri lokasyonu:** Müşteri sahasında (yerel tablet/sunucu) veya İsviçre/AB bulut opsiyonu
- **Entegrasyonlar:** Standart NDT A-scan / B-scan kalınlık çıktıları, CSV/PDF rapor, IDMS/SAP aktarımı

## Referanslar

- Chevron & Avrupa/ABD Rafineri NDT Servis Sağlayıcıları (Acuren, Mistras, Terra Drone, Bilfinger) – ticari – petrol-gaz (kaynak: bağımsız) https://voliro.com
- Holcim & Ağır Sanayi Tesisleri – ticari – ağır-sanayi (kaynak: şirket beyanı) https://voliro.com

## Finansman ve ticari

- **Toplam fon:** 23M USD  |  **Son tur:** Series A + Uzatma (2024-2025, Cherry Ventures & noa)
- **Yatırımcılar:** Cherry Ventures, noa (formerly A/O), UBS, ETH Zurich Foundation
- **TR partner:** Global NDT servis firmalarıyla (Mistras, Bilfinger, Terra Drone) çalışıyor; Türkiye'de yerel NDT servis partneri üzerinden PoC yapılabilir  |  **Fiyat bilgisi:** Yıllık RaaS abonelik modeli veya 1–2 haftalık saha NDT servis PoC'si (15.000–25.000 EUR bandında kurgulanabilir)

## Kırmızı bayraklar

- 🟡 ATEX/IECEx sertifikası bulunmadığından aktif Zone 1 içinde yalnız gaz ölçümü + sıcak iş izni (Hot Work Permit) veya duruşta kullanılabilir
- 🟡 Türkiye'ye drone ve LiPo batarya geçici ithalatı yerine Avrupa/Bölge NDT servis partneri üzerinden hizmet alımı tercih edilmelidir

## İlk görüşmede sorulacaklar

- Bulut senkronizasyonu tamamen kapatılarak tüm NDT A-scan ve kamera verileri yalnızca yerel tablette/on-prem ortamda tutulabiliyor mu?
- Tüpraş İzmir veya İzmit rafinerisinde 5 depolama tankı + 1 baca için 1 haftalık UT ve PEC (CUI) PoC saha demosunun toplam maliyeti nedir?
- Türkiye'de veya yakın bölgede Voliro T operatörü olan yetkili NDT servis partneriniz kimdir?

## Kaynaklar

- [T1] [Voliro Resmi Web Sitesi – Voliro T Airborne NDT Robot](https://voliro.com) 2026-11-14
- [T1] [Voliro 23M USD Series A Yatırım Duyurusu](https://voliro.com/blog/voliro-extends-series-a-to-23m/) 2026-11-14
- [T2] [BINDT – Voliro Ultrasonic & PEC Aerial Inspection](https://www.bindt.org) 2026-11-14

## Notlar

Portföydeki Flyability (kapalı alan görsel/UT) ve Alerion'u dış cephe temaslı PEC/yüksek sıcaklık NDT kabiliyetiyle tamamlar; ayrıca Tüpraş Ventures CVC için Series A aşamasında güçlü adaydır.