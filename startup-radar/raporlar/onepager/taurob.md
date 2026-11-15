# Taurob – Startup One-Pager

**Skor: 91.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://taurob.com
- **Ülke / kuruluş:** Avusturya / 2010
- **Çalışan:** 30-60  |  **Tip:** Startup / Scale-up
- **Alan:** robotik-drone – ATEX / IECEx Zone 1 Sertifikalı Paletli Otonom Rafineri Denetim Robotu
- **TRL:** TRL 9

## Ne yapıyor?

Viyana merkezli Taurob, TotalEnergies ARGOS yarışmasını kazanarak geliştirdiği ATEX/IECEx Zone 1 sertifikalı paletli otonom yer robotu (Taurob Inspector) ile rafineri ve offshore tesislerde otonom gaz kaçağı, termal, akustik ve gösterge okuma devriyesi yapar.

## Tüpraş için kullanım alanı

- İzmit ve İzmir rafinerileri Zone 1 proses ünitelerinde gece/vardiya otonom operatör turu, akustik sızıntı ve termal anomali tespiti
- ATEX sertifikalı otonom şarj istasyonu (docking station) ile insan müdahalesiz sürekli saha görevi
- ANYbotics (bacaklı) ve ExRobotics (tekerlekli/paletli) ile doğrudan teknik/ticari kıyaslama adayı

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Rafineri Zone 1 ünitelerinde otonom rutin devriye ve hidrojen/gaz kaçağı izleme ihtiyacına birebir uyumludur. |
| Referans & kanıt | 20 | 5 | TotalEnergies ARGOS birinciliği ve Equinor ile gerçek saha kullanımları bağımsız kaynaklarla kanıtlıdır. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | ATEX/IECEx Zone 1 IIB+H2 sertifikası ve ATEX şarj istasyonu ile en üst düzey saha güvenliğine sahiptir. |
| Mimari & veri güvenliği | 15 | 4 | On-prem kontrol sunucusu ile dış buluta veri çıkarmadan çalışabilir. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 ticari sistem; uzun süreli saha testlerinden geçmiştir. |
| Şirket sağlığı & vaat | 10 | 4 | TotalEnergies ve Equinor gibi devlerle uzun vadeli JIP kontratlarına sahiptir. |
| Ticari uygulanabilirlik | 10 | 3 | Ağır Ex-proof robot ve batarya lojistiği/gümrüğü ile 30K EUR PoC tavanına sığması için kısa süreli RaaS/demo paketi şarttır. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Var – ATEX / IECEx Zone 1 (II 2G Ex db eb ib pxb IIB+H2 T4 Gb) – hidrojen (H2) ortamı dahil tam sertifikalı
- **IP / sıcaklık:** IP67, -20°C .. +60°C
- **Haberleşme:** Endüstriyel Wi-Fi, Private 4G/LTE / 5G, çevrimdışı otonom görev tamamlama
- **Deployment:** On-prem / yerel kontrol odası sunucusu ve edge AI işleme  |  **Veri lokasyonu:** Rafineri içi yerel sunucu (OT/SCADA ağı içinde izole çalışabilir)
- **Entegrasyonlar:** ROS, REST API, OPC UA, SAP PM, OSIsoft PI, dijital ikiz platformları

## Referanslar

- TotalEnergies (ARGOS Challenge birincisi + Shetland & Kuzey Denizi saha dağıtımı) – ticari – petrol-gaz (kaynak: müşteri) https://totalenergies.com
- Equinor (Johan Sverdrup ve offshore otonom robot ortaklığı) – ticari – petrol-gaz (kaynak: bağımsız) https://www.offshore-energy.biz
- OGCI / Net Zero Technology Centre (OGRIP ortak endüstri projesi) – pilot – petrol-gaz (kaynak: bağımsız) https://taurob.com

## Finansman ve ticari

- **Toplam fon:** 15M+ EUR (JIP + OGCI / TotalEnergies / Equinor kontrat ve yatırım desteği)  |  **Son tur:** Stratejik Endüstriyel Ortaklık / Büyüme
- **Yatırımcılar:** TotalEnergies, Equinor, Net Zero Technology Centre (NZTC), FFG Austria
- **TR partner:** Avusturya merkezli doğrudan Avrupa saha mühendisliği desteği; Türkiye yerel partneri teyit edilecek  |  **Fiyat bilgisi:** Kısa dönemli saha demosu veya RaaS kiralama modeli görüşmede netleştirilecek (CAPEX yüksek, PoC kiralaması 25-35K EUR bandında müzakere edilmeli)

## Kırmızı bayraklar

- 🟡 Ağır Ex-proof bataryalı robotun Türkiye'ye geçici ithalatı (ATA Karnesi / UN 3480) ve PoC bütçe tavanı (30K EUR) aşım riski
- 🟡 Türkiye içinde yerleşik bakım/servis ekibi bulunmuyor; arıza halinde Viyana'dan destek gerekiyor

## İlk görüşmede sorulacaklar

- ATEX Zone 1 (IIB+H2) sertifika numarasını ve otonom şarj istasyonunun Ex belgesini paylaşabilir misiniz?
- Tüpraş rafinerisinde 4 haftalık saha PoC'si için tüm lojistik dahil 25.000–30.000 EUR aralığında kiralama modeliniz var mı?
- Robotun topladığı görüntü ve LiDAR verileri %100 rafineri içi on-prem sunucuda saklanabiliyor mu?

## Kaynaklar

- [T1] [Taurob Resmi Web Sitesi – Taurob Inspector ATEX Zone 1](https://taurob.com) 2026-11-14
- [T1] [TotalEnergies ARGOS Challenge & OGRIP Otonom Robot Programı](https://totalenergies.com) 2026-11-14
- [T2] [The Robot Report – Taurob & Equinor Offshore/Refinery Robotics](https://www.therobotreport.com) 2026-11-14

## Notlar

ANYbotics ve ExRobotics ile birlikte dünyadaki 3 gerçek Zone 1 otonom yer robotundan biri.