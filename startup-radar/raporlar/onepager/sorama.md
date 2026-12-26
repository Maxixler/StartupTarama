# Sorama – Startup One-Pager

**Skor: 89.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.sorama.eu
- **Ülke / kuruluş:** Hollanda / 2009
- **Çalışan:** 35-60  |  **Tip:** Startup / Scale-up (TU Eindhoven Spin-off)
- **Alan:** iiot-sensor – Sabit & Robot Üstü ATEX Akustik Monitör (L642Ex) ve El Tipi Akustik Kamera (CAM iV64Ex)
- **TRL:** TRL 9

## Ne yapıyor?

Hollanda Eindhoven merkezli Sorama, DEKRA onaylı ATEX/IECEx sertifikalı sabit/robot üstü akustik izleme sensörü (Sorama L642Ex) ve el tipi akustik kamerası (CAM iV64Ex) ile rafinerilerde 7/24 gaz kaçağı, elektrik kısmi deşarj ve mekanik rulman/vana anomalilerini ses haritasıyla tespit eder.

## Tüpraş için kullanım alanı

- Kritik kompresör, hidrojen ünitesi ve yüksek basınçlı boru köprülerinde 7/24 sabit ATEX akustik monitör (L642Ex) ile anlık kaçak ve mekanik arıza tespiti
- Otonom saha robotlarına (ANYbotics / ExRobotics / Spot) entegre edilerek akustik devriye kabiliyeti kazandırma
- Yüksek gerilim trafo merkezlerinde kapak açmadan kısmi deşarj (partial discharge) tespiti

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Hem 7/24 sabit ATEX akustik monitör (L642Ex) hem el tipi kamera sunmasıyla Distran'dan ayrışır ve sürekli izleme ihtiyacını çözer. |
| Referans & kanıt | 20 | 4 | Shell ve Avrupa kimya/rafineri tesislerinde saha referansları mevcuttur. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | DEKRA ATEX/IECEx sertifikalı ve IP66 dış ortam dayanımlıdır. |
| Mimari & veri güvenliği | 15 | 4 | Yerel ağda (PoE/MQTT/REST API) dış buluta çıkmadan entegre edilebilir. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, ticari olarak sahada çalışan ürün ailesi. |
| Şirket sağlığı & vaat | 10 | 4 | BOM Brabant Ventures ve AB fonlarıyla desteklenen istikrarlı Hollanda şirketi. |
| Ticari uygulanabilirlik | 10 | 4 | 20-30K EUR PoC bütçesiyle sabit + mobil hibrit deneme kurgulanabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Var – DEKRA onaylı ATEX / IECEx Zone 2 (ve Ex koruma muhafazalı L642Ex sabit/robotik monitör + CAM iV64Ex)
- **IP / sıcaklık:** IP66 (L642Ex sabit monitör), -20°C .. +55°C
- **Haberleşme:** PoE / Ethernet, Wi-Fi, REST API, MQTT / Modbus TCP
- **Deployment:** On-prem / Edge AI işleme veya Sorama Portal hibrit kurulum  |  **Veri lokasyonu:** Müşteri yerel ağı (On-prem API/RTSP) veya AB (Hollanda) bulut
- **Entegrasyonlar:** REST API, MQTT, SCADA/DCS, VMS (Video Yönetim Sistemleri) ve SAP PM

## Referanslar

- Shell (Pernis/Moerdijk rafineri ve enerji tesislerinde sabit ve mobil akustik izleme) – ticari – petrol-gaz (kaynak: bağımsız) https://www.sorama.eu
- Boston Dynamics & Endüstriyel Robotik Ekosistemi (L642Ex akustik yük entegrasyonu) – ticari – ağır-sanayi (kaynak: bağımsız) https://www.sorama.eu

## Finansman ve ticari

- **Toplam fon:** 8M+ EUR  |  **Son tur:** Büyüme Yatırımı / AB Horizon & Hollanda İnovasyon Fonları
- **Yatırımcılar:** BOM Brabant Ventures, TU Eindhoven Holding, EU Horizon
- **TR partner:** Avrupa merkezli doğrudan satış ve küresel distribütör ağı; Türkiye partneri görüşmede netleştirilecek  |  **Fiyat bilgisi:** El kamerası veya 1-2 adet sabit L642Ex monitörlü PoC paketi 15.000–28.000 EUR bütçe aralığına uygundur

## Kırmızı bayraklar

- 🟡 Sorama Portal bulut servisi yerine %100 yerel (on-prem) API/edge modunda çalışma lisansı PoC sözleşmesinde şart koşulmalıdır
- 🟡 Sabit L642Ex monitör için sahada Ex-proof PoE/güç bağlantısı gereksinimi Enstrüman/Elektrik ekibiyle kontrol edilmelidir

## İlk görüşmede sorulacaklar

- Sorama L642Ex sabit monitörleri Sorama Portal bulutuna bağlamadan tamamen Tüpraş içi yerel ağda (MQTT/REST API) çalıştırabiliyor muyuz?
- DEKRA ATEX/IECEx sertifikalarının tam Zone ve Gaz Grubu (IIA/IIB/IIC) kapsamı nedir?
- 1 adet L642Ex sabit monitör + 1 adet CAM iV64Ex el kamerasından oluşan 8 haftalık PoC kiralama/satın alma teklifiniz nedir?

## Kaynaklar

- [T1] [Detect Hydrogen Leaks in ATEX Conditions | Sorama](https://sorama.eu/detect-hydrogen-leaks-from-a-distance-in-atex-conditions) 2026-12-26
- [T1] [Sorama CAM iV64Ex Documentation](https://sorama.eu/products/camiv64-ex/cam-iv64ex-documentation/) 2026-12-26
- [T1] [Leak Detection - Sorama Acoustic Cameras](https://sorama.eu/leak-detection) 2026-12-26

## Notlar

Sabit 7/24 ATEX akustik izleme (L642Ex) kabiliyetiyle rafineri kritik üniteleri için yüksek katma değerli aday.