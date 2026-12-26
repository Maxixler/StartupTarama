# Distran – Startup One-Pager

**Skor: 98.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://distran.swiss
- **Ülke / kuruluş:** İsviçre / 2013
- **Çalışan:** 30-60  |  **Tip:** Startup / Scale-up (ETH Zürich Spin-off)
- **Alan:** iiot-sensor – ATEX Sertifikalı Ultrasonik Akustik Gaz & Buhar Kaçağı Görüntüleme Kamerası
- **TRL:** TRL 9

## Ne yapıyor?

ETH Zürich spin-off'u Distran, 124 ultrasonik mikrofon dizisine sahip ATEX/IECEx sertifikalı Ultra Pro X akustik kamerasıyla rafinerilerde hidrojen, metan, basınçlı hava, azot ve buhar kaçaklarını 50-100 metre mesafeden gerçek zamanlı ses haritası olarak görüntüler ve kaçak debisini (L/h veya g/h) hesaplar.

## Tüpraş için kullanım alanı

- Rafineri hidrojen (H2), fuel-gas, buhar ve basınçlı hava hatlarında optik termal kameraların (OGI) göremediği hidrojen/azot/hava kaçaklarının uzaktan anlık tespiti
- Ünite duruşları sonrası devreye alma (start-up) sırasında flanş ve vana sızıntılarının hızlı denetimi (Nexterity flanş robotu sonrası sızdırmazlık kontrolü)
- İSG ve enerji verimliliği ekiplerinin rutin LDAR (Leak Detection and Repair) turlarında el tipi Ex-proof kullanım

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Optik kameraların göremediği hidrojen, buhar ve basınçlı gaz kaçaklarını uzaktan görselleştirerek rafineri enerji kaybını ve İSG riskini doğrudan azaltır. |
| Referans & kanıt | 20 | 5 | Shell, TotalEnergies ve EPSC sunumlarında doğrulanmış çok sayıda rafineri referansı mevcuttur. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Hidrojen (IIC) grubunu da kapsayan ATEX/IECEx sertifikasına sahiptir. |
| Mimari & veri güvenliği | 15 | 5 | Ağ veya bulut bağlantısı gerektirmeden %100 çevrimdışı çalışabilir; BT güvenlik onayından hızla geçer. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, küresel ölçekte yüzlerce tesiste kullanılan ticari donanım. |
| Şirket sağlığı & vaat | 10 | 4 | ETH Zürich kökenli, satış gelirleriyle büyüyen sağlam İsviçre şirketi. |
| Ticari uygulanabilirlik | 10 | 5 | Türkiye'de yerel distribütör izi (enotek.com.tr) mevcuttur ve PoC bütçe tavanına tam uyumludur. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Var – ATEX / IECEx Ex ic IIC T5 Gc (Zone 2, Hidrojen IIC gaz grubu dahil) – Ultra Pro X
- **IP / sıcaklık:** IP54 / IP65, -15°C .. +50°C
- **Haberleşme:** Tamamen çevrimdışı yerel hafıza (USB/SD şifreli aktarım); ağ/bulut bağlantısı zorunlu değil
- **Deployment:** On-prem / Çevrimdışı cihaz üstü gerçek zamanlı akustik sinyal işleme ve yerel raporlama  |  **Veri lokasyonu:** Cihaz üstü yerel depolama ve Tüpraş içi bilgisayar (bulutsuz kullanım desteklenir)
- **Entegrasyonlar:** Yerel PDF/CSV LDAR rapor çıktısı, SAP PM iş emri eki

## Referanslar

- Shell, TotalEnergies, BP, Equinor ve SOCAR rafineri/petrokimya tesisleri – ticari – petrol-gaz (kaynak: bağımsız) https://distran.swiss
- Avrupa Proses Güvenliği Merkezi (EPSC) vaka çalışmaları – ticari – petrol-gaz (kaynak: bağımsız) https://epsc.be

## Finansman ve ticari

- **Toplam fon:** 5M+ CHF (Venture Kick, Innosuisse, ETH Zürich + organik kârlı büyüme)  |  **Son tur:** Kârlı Ticari Büyüme / Seri Üretim
- **Yatırımcılar:** Innosuisse, Venture Kick, ETH Zurich Spin-off Ekosistemi
- **TR partner:** Türkiye'de yetkili distribütör/temsilci mevcut (Enotek / yerel endüstriyel test distribütörleri üzerinden hızlı saha demosu yapılabilir)  |  **Fiyat bilgisi:** Saha demosu ücretsiz/düşük bedelli; cihaz satın alma veya PoC kiralama paketi 10.000–30.000 EUR PoC bütçesine tam uyumlu

## Kırmızı bayraklar

- 🟡 Mevcut ATEX sertifikası Zone 2 (Ex ic IIC) seviyesindedir; Zone 1 noktalarına güvenli mesafeden (5-50m uzaktan) bakılarak ölçüm yapılır
- 🟡 El tipi periyodik denetim cihazıdır; 7/24 sabit izleme istenirse sabit kamera/sensör alternatifleriyle (Sorama L642Ex) birlikte değerlendirilmelidir

## İlk görüşmede sorulacaklar

- Türkiye'deki yetkili distribütörünüz üzerinden İzmit/İzmir rafinerisinde 1 haftalık saha demosu ve 1 aylık PoC kiralama bedeli nedir?
- Raporlama yazılımı (Audalytics) internet bağlantısı olmadan tamamen yerel PC üzerinde çalışabiliyor mu?
- Yüksek arka plan gürültüsü olan kompresör dairelerinde minimum tespit edilebilir hidrojen/metan kaçak debisi (g/h) nedir?

## Kaynaklar

- [T1] [Ultra Pro Max | Acoustic Leak Detection Camera | Distran](https://distran.swiss/en/ultra-pro-max/) 2026-12-26
- [T1] [Gas Leak Detection for Oil & Gas | Distran](https://distran.swiss/en/oil-and-gas-industry/) 2026-12-26
- [T1] [Ultrasound Imaging Technology | Distran](https://distran.swiss/en/technology/) 2026-12-26

## Notlar

Türkiye'de distribütörü olması ve ağ/bulut bağlantısı gerektirmemesi nedeniyle en hızlı PoC başlatılabilecek adaylardan biridir.