# Samp – Startup One-Pager

**Skor: 89.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  📂 Portföyde mevcut (Takipte)

## Kimlik kartı

- **Web:** https://get-samp.com
- **Ülke / kuruluş:** Fransa / 2019
- **Çalışan:** 25-50  |  **Tip:** startup
- **Alan:** dijital-ikiz-3d – 3B LiDAR Lazer Tarama ile Eski P&ID Şemalarını Otomatik Eşleştiren AI (Shared Reality)
- **TRL:** 9

## Ne yapıyor?

Paris merkezli Samp, birkaç gün içinde tamamlanan 3B lazer/360° saha taramalarını patentli yapay zekâsıyla işleyerek boru, vana ve ekipmanları mevcut eski P&ID çizimleri ve CMMS etiketleriyle otomatik eşleştiren 'Shared Reality' görsel tesis ikizini geliştirir.

## Tüpraş için kullanım alanı

- Kahverengi saha (brownfield) rafineri ünitelerinde sahadaki gerçek durum (as-built) ile eski P&ID revizyonları arasındaki farkların duruş öncesi otomatik tespiti
- Mühendislik, revizyon (revamp) ve iş izni/LOTO hazırlığında sahaya gitmeden 3B tarama üzerinden P&ID hat takibi
- SAP PM ekipman etiketlerinin 3B görsel konumlarıyla bağlamsallaştırılması

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Rafinerilerdeki en kronik mühendislik sorunlarından biri olan 'güncel olmayan P&ID ve as-built uyumsuzluğu'nu doğrudan hedef alır. |
| Referans & kanıt | 20 | 4 | TRAPIL petrol terminalleri, Teréga gaz tesisleri ve Suez'de ticari kullanımı doğrulanmıştır. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Sahaya kalıcı donanım bırakmaz; mevcut veya kiralık LiDAR tarayıcı çıktılarıyla birkaç günde model üretir. |
| Mimari & veri güvenliği | 15 | 4 | ISO 27001 sertifikalı Avrupa altyapısı; rafineri 3B tesis geometrisi hassas olduğundan on-prem/özel VPC şartı sözleşmede netleştirilmelidir. |
| Teknoloji olgunluğu | 10 | 4 | TRL 9; büyük endüstriyel tesislerde canlı üretimde. |
| Şirket sağlığı & vaat | 10 | 4 | Ekim 2024'te Promus Ventures ve endüstriyel fon Kvanted liderliğinde yeni tur kapattı; odaklanmış derin teknoloji ekibi. |
| Ticari uygulanabilirlik | 10 | 5 | Donanım gümrüğü gerektirmez; tek ünitelik nokta bulutu + 30-50 P&ID yaprağı ile 15-25K EUR PoC bütçesine tam oturur. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Yazılım platformu; saha taraması gaz ölçümü/iş izni altında standart yersel LiDAR/SLAM tarayıcılarla yapılır
- **IP / sıcaklık:** Yazılım / Tarayıcı bağımsız
- **Haberleşme:** HTTPS / REST API (Tarama verisi çevrimdışı yüklenebilir)
- **Deployment:** hibrit  |  **Veri lokasyonu:** AB izole tek kiracılı bulut (ISO 27001) veya kurumsal VPC dağıtımı
- **Entegrasyonlar:** SAP PM, IBM Maximo, AVEVA, AutoCAD, standart E57/LAS nokta bulutu ve PDF/DEXPI P&ID

## Referanslar

- Teréga (Doğalgaz İletim & Depolama) – satış – oil-gas (kaynak: müşteri) https://get-samp.com/customers/
- Suez & Veolia Endüstriyel Tesisler – satış – endüstriyel-su-enerji (kaynak: bağımsız) https://eu-startups.com/2024/10/paris-based-samp-secures-e6-million-to-accelerate-modernisation-of-sensitive-industrial-sites/
- TRAPIL (Petrol Boru Hattı & Terminal) – satış – oil-gas (kaynak: müşteri) https://get-samp.com/

## Finansman ve ticari

- **Toplam fon:** €10M+  |  **Son tur:** Series A (€6M, Ekim 2024)
- **Yatırımcılar:** Promus Ventures, Kvanted, Innovacom
- **TR partner:** Doğrudan Avrupa ekibi (yerel 3B lazer tarama servis bürolarının E57 çıktısını doğrudan kabul eder)  |  **Fiyat bilgisi:** Tek bir proses ünitesi PoC tarama+P&ID eşleştirme projesi 15–28K EUR bandında kurgulanmaya uygun

## Kırmızı bayraklar

- 🟡 Rafineri 3B nokta bulutu ve P&ID şemaları kritik tesis güvenlik verisidir; dış çok-kiracılı SaaS yerine izole VPC veya on-prem kurulum BT/SRM tarafından şart koşulmalıdır.
- 🟡 Çok eski, düşük çözünürlüklü el çizimi P&ID taramalarında otomatik etiket yakalama doğruluğu PoC'de ölçülmelidir.

## İlk görüşmede sorulacaklar

- Tesis 3B lazer tarama verileri ve P&ID PDF'leri kurum dışına çıkmadan on-prem veya müşteri kontrolündeki özel VPC'de işlenebiliyor mu?
- Seçilecek örnek bir proses ünitesinde (yaklaşık 40 P&ID paftası) 4-6 haftalık PoC toplam bedeli 15-25K EUR aralığında sunulabilir mi?
- AVEVA ve SAP PM ile çift yönlü etiket senkronizasyonu nasıl çalışıyor?

## Kaynaklar

- [T1] [Samp Shared Reality – 3D Digital Twin & P&ID Platform](https://get-samp.com/) 2026-12-10
- [T2] [Samp secures €6M to modernise sensitive industrial sites](https://eu-startups.com/2024/10/paris-based-samp-secures-e6-million-to-accelerate-modernisation-of-sensitive-industrial-sites/) 2026-12-10
- [T1] [Samp Industrial Customer Deployments (TRAPIL, Teréga, Veolia)](https://get-samp.com/customers/) 2026-12-10

## Notlar

Açık İnovasyon '3B Lazer Tarama & Dijital İkiz (dijital-ikiz-3d)' odak alanı öncelikli PoC adayı.