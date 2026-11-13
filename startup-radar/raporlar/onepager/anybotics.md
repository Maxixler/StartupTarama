# ANYbotics – Startup One-Pager

**Skor: 93.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-11-13  |  📂 Portföyde mevcut (Araştırılacak)

## Kimlik kartı

- **Web:** https://www.anybotics.com
- **Ülke / kuruluş:** İsviçre / 2016
- **Çalışan:** 150-200  |  **Tip:** scale-up
- **Alan:** robotik-drone – Dört bacaklı otonom Ex/ATEX denetim robotu (ANYmal X)
- **TRL:** 8-9

## Ne yapıyor?

ETH Zürich spin-off'u olan ANYbotics, endüstriyel tesislerde otonom rutin devriye, termal/akustik/görsel muayene ve gaz kaçağı tespiti yapan dört bacaklı ANYmal ve dünyanın ilk Ex-sertifikalı bacaklı robotu ANYmal X'i geliştirir.

## Tüpraş için kullanım alanı

- İzmit/İzmir rafinerisi ATEX Zone 1 ve Zone 2 proses ünitelerinde merdivenli/çok katlı platformlarda otonom gösterge okuma, termal ekipman izleme ve akustik buhar/gaz kaçağı tespiti
- İnsansız gece vardiyası devriyeleri ve tehlikeli ünitelerde (FCC, Hidrokraker, Kükürt Giderme) operatör maruziyetinin azaltılması
- SAP PM / CMMS ve dijital ikiz platformlarına (SAMP vb.) otonom görsel-termal-akustik anomali verisi aktarımı

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Tüpraş rafinerilerindeki merdivenli proses ünitelerinde otonom rutin kontrol, termal ve akustik kaçak tespiti ihtiyacına birebir uyumlu. |
| Referans & kanıt | 20 | 5 | Equinor, PETRONAS, Shell, BP, BASF ve Aramco gibi Tier-1 rafineri/enerji devlerinde saha konuşlandırmaları ve ticari teslimatları kanıtlanmış. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Kewazo ve diğer robotların takıldığı ATEX engelini ANYmal X ile aşmış durumda; ATEX/IECEx Zone 1 IIB T4 sertifikalı tek dört bacaklı robot. |
| Mimari & veri güvenliği | 15 | 4 | On-prem sunucu kurulumu ve OPC UA/REST API üzerinden yerel ağda (OT/DMZ) buluta veri çıkarmadan çalışma desteği mevcut. |
| Teknoloji olgunluğu | 10 | 5 | TRL 8-9; ANYmal D sahada binlerce saat çalışmış, ANYmal X ticari seri teslimat aşamasında. |
| Şirket sağlığı & vaat | 10 | 5 | 130M$+ yatırım, Aramco Ventures stratejik yatırımcı, güçlü ETH Zürich mühendislik ekibi. |
| Ticari uygulanabilirlik | 10 | 3 | Birim robot maliyeti ve İsviçre'den geçici ithalat/gümrük süreçleri nedeniyle 15-30K EUR PoC bütçesine sığması için kısa süreli saha demosu veya RaaS kurgusu gerekir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Var – ANYmal X: ATEX & IECEx Zone 1 ve Zone 2, Ex II 2G IIB T4 (Bureau Veritas sertifikalı, nitrojen basınçlı gövde ve alev sızdırmaz modüller)
- **IP / sıcaklık:** IP67, -20°C ile +50°C arası
- **Haberleşme:** 4G/LTE, Özel 5G, Wi-Fi (bağlantı koptuğunda tam otonom görev devamı ve yerel tamponlama)
- **Deployment:** hibrit  |  **Veri lokasyonu:** On-prem sunucu (ANYmal API / OPC UA / yerel veri merkezi) veya AB Bulut
- **Entegrasyonlar:** SAP PM, IBM Maximo, Cognite Data Fusion, OPC UA, REST API, Energy Robotics

## Referanslar

- Equinor – satış – oil-gas (kaynak: müşteri) https://www.anybotics.com/news/anybotics-starts-deliveries-of-anymal-x/
- PETRONAS – satış – oil-gas (kaynak: bağımsız) https://www.anybotics.com/news/petronas-and-anybotics-scale-up-robotic-inspections/
- Shell & BP – pilot – oil-gas (kaynak: bağımsız) https://www.anybotics.com/anymal-x/
- SLB & Aramco – partner – oil-gas (kaynak: bağımsız) https://techcrunch.com/2024/12/10/anybotics-adds-60m-to-series-b/

## Finansman ve ticari

- **Toplam fon:** $130M+  |  **Son tur:** Series B Uzatma ($60M, Aralık 2024)
- **Yatırımcılar:** Aramco Ventures, Walden Catalyst, NGP Capital, Bessemer Venture Partners, Qualcomm Ventures, Swisscom Ventures
- **TR partner:** Doğrudan / SLB küresel entegratör ortaklığı (Türkiye yerel distribütör teyit edilmeli)  |  **Fiyat bilgisi:** Yüksek CAPEX veya RaaS (Robot-as-a-Service) yıllık kiralama modeli; standart 10-30K EUR PoC bütçesini aşabilir

## Kırmızı bayraklar

- 🟡 Birim donanım/RaaS maliyeti standart 15-30K EUR PoC bütçesinin üzerinde olabilir; ücretli kısa dönem saha testi (2-4 hafta) pazarlığı yapılmalı.
- 🟡 ANYmal X Gas Group IIB sertifikalıdır; hidrojen yoğun ünitelerde (IIC gerektiren bölgeler) kullanım sınırları İSG/ATEX ekibiyle teyit edilmelidir.
- 🟡 İsviçre'den robot ve batarya (UN 3480 Lityum-İyon) gümrük/geçici ithalat lojistiği (AEInnova/Aloxy dersleri).

## İlk görüşmede sorulacaklar

- ANYmal X için Türkiye'de 2-4 haftalık ücretli bir saha PoC paketi (mühendis desteği dahil) 20-30K EUR bandında kurgulanabilir mi?
- Hidrojen (IIC) içeren üniteler dışında kalan IIB Zone 1/2 sahalar için IECEx sertifika numarası ve ATEX uygunluk beyanı paylaşılabilir mi?
- Türkiye'de yerel bakım/servis partneriniz var mı, yoksa SLB üzerinden mi destek veriliyor?
- Tamamen air-gapped (internete kapalı) on-prem kurulumda yazılım lisanslama ve güncelleme nasıl yapılıyor?

## Kaynaklar

- [T3] [ANYmal X – Ex-proof Legged Inspection Robot Technical Specifications](https://www.anybotics.com/anymal-x/) 2026-11-13
- [T1] [ANYbotics Starts Commercial Deliveries of ANYmal X to Equinor and DSM-Firmenich](https://www.anybotics.com/news/anybotics-starts-deliveries-of-anymal-x/) 2026-11-13
- [T2] [ANYbotics raises additional $60M Series B backed by Aramco Ventures](https://techcrunch.com/2024/12/10/anybotics-adds-60m-to-series-b/) 2026-11-13

## Notlar

12.11.2026 tarihli kullanıcı notunda ('Claroty, anybotics bunları araştır') açıkça inceleme listesine alınmıştır.