# Imubit – Startup One-Pager

**Skor: 93.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  📂 Portföyde mevcut (Takipte)

## Kimlik kartı

- **Web:** https://imubit.com
- **Ülke / kuruluş:** ABD / 2016
- **Çalışan:** 100-150  |  **Tip:** scale-up
- **Alan:** endustriyel-ai – Rafineriye Özel Kapalı Çevrim Sinir Ağı (CLNN) Gerçek Zamanlı Proses Optimizasyonu
- **TRL:** 9

## Ne yapıyor?

Houston merkezli Imubit, doğrudan petrol rafinerileri (FCC, Ham Petrol Distilasyon, Hidrokraker, Alkilasyon) için geliştirdiği Kapalı Çevrim Sinir Ağı (Closed-Loop Neural Network - CLNN) teknolojisiyle DCS/APC sistemlerine gerçek zamanlı optimal set değerleri yazarak ürün verimini ve enerji verimliliğini artırır.

## Tüpraş için kullanım alanı

- FCC, CDU/VDU ve Hidrokraker ünitelerinde doğrusal klasik APC modellerinin yetersiz kaldığı ham petrol geçişlerinde kapalı çevrim kârlılık ve enerji optimizasyonu
- Fırın yanma verimi ve fraksiyonlama kolonu refluks/buhar tüketiminin gerçek zamanlı düşürülmesi

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | %100 rafineri ve petrokimya proses optimizasyonuna odaklanmış dikey uzmanlık; ünite başına yıllık milyonlarca dolar marj etkisi potansiyeli. |
| Referans & kanıt | 20 | 5 | Dünya genelinde 60'tan fazla rafineri/petrokimya ünitesinde gerçek kapalı çevrimde (DCS'e yazarak) çalışıyor. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Yeni enstrüman gerektirmez; mevcut DCS, APC ve PI Historian altyapısını kullanır. |
| Mimari & veri güvenliği | 15 | 4 | Çalışma zamanı (runtime) modeli tamamen rafineri DMZ/OT sunucusunda on-prem koşar; model eğitimi sırasında dış buluta anonim veri çıkarılmaması şart koşulmalıdır. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; ağır rafineri ünitelerinde kanıtlanmış. |
| Şirket sağlığı & vaat | 10 | 5 | 80M$+ fonlama ve güçlü rafineri APC/kontrol mühendisliği kadrosu. |
| Ticari uygulanabilirlik | 10 | 3 | Tam kapalı çevrim ticari lisanslar 100K+ USD seviyesindedir; 15-30K EUR PoC bütçesiyle ancak tek ünite geçmiş PI verisi üzerinden gölge mod (shadow-mode) fizibilitesi yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Kontrol odası / DMZ sunucu yazılımı; mevcut DCS ve APC katmanı üzerinde çalışır
- **IP / sıcaklık:** Veri merkezi / Kontrol odası sunucusu
- **Haberleşme:** OPC DA / OPC UA / Modbus (DCS & Historian DMZ köprüsü)
- **Deployment:** on-prem  |  **Veri lokasyonu:** Rafineri OT/DMZ içi on-prem çıkarım (inference) düğümü + operatör emniyet zarfı kilidi
- **Entegrasyonlar:** Honeywell Experion, Yokogawa CENTUM, Emerson DeltaV, Aspen DMC3, AVEVA PI System

## Referanslar

- Kuzey Amerika & Avrupa Bağımsız Rafinerileri (60+ Kapalı Çevrim Ünite) – satış – rafineri (kaynak: müşteri) https://imubit.com/resources/
- Insight Partners $50M Rafineri AI Büyüme Yatırımı – partner – rafineri-yazılım (kaynak: bağımsız) https://imubit.com/company/

## Finansman ve ticari

- **Toplam fon:** $80M+  |  **Son tur:** Series B+ ($50M, Insight Partners)
- **Yatırımcılar:** Insight Partners, Zeev Ventures, Spider Capital
- **TR partner:** Doğrudan ABD/Avrupa rafineri proses mühendisliği ekibi  |  **Fiyat bilgisi:** Ünite bazlı yıllık değer paylaşımı / lisans; PoC aşaması genellikle geçmiş PI Historian verisi üzerinde çevrimdışı 'Değer Kanıtlama (Value Assessment)' olarak başlar

## Kırmızı bayraklar

- 🟡 Model eğitimi aşamasında geçmiş proses tarihçesi (PI Historian) verisinin yurt dışı buluta çıkarılmaması, eğitimin de on-prem/izole ortamda yapılması zorunlu tutulmalıdır.
- 🟡 Tam kapsamlı ticari abonelik maliyeti yüksektir; ilk adım 20-30K EUR tavanlı 'Gölge Mod / Çevrimdışı Ünite Değer Analizi' olarak sınırlandırılmalıdır.

## İlk görüşmede sorulacaklar

- Model eğitimi (training) dahil tüm veri işleme süreci %100 tesis içi on-prem GPU sunucularda yürütülebiliyor mu?
- Mevcut Aspen DMC / Honeywell APC katmanını devre dışı bırakmadan üst katman hedef optimizasyonu olarak nasıl entegre oluyorsunuz?
- Tek bir distilasyon veya FCC ünitesi için 4 haftalık gölge mod PoC bütçesi 25K EUR altında kurgulanabilir mi?

## Kaynaklar

- [T1] [Imubit – Closed Loop Neural Network Platform for Refineries](https://imubit.com/) 2026-12-10
- [T1] [Imubit Refinery FCC, Hydrocracker & Crude Unit Case Studies](https://imubit.com/resources/) 2026-12-10
- [T2] [Hydrocarbon Processing – Closed-Loop AI in Refining Operations](https://www.hydrocarbonprocessing.com/) 2026-12-10

## Notlar

Endüstriyel AI & Kapalı Çevrim Proses Optimizasyonu kıyaslama lideri.