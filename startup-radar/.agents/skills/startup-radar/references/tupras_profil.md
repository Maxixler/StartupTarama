# Tüpraş Profili ve PoC Sürecinden Çıkan Dersler (DAHİLİ)

> Kaynak: Eren Kale'nin 09.09–12.11.2026 notları ve "Şirket Takip" Excel'i. Bu dosya dahilidir;
> içeriği web aramalarına yazılmaz.

## 1. Kim için tarıyoruz?

- **Ekip:** Tüpraş Strateji, İnovasyon ve Sürdürülebilirlik → İnovasyon / Açık İnovasyon (Koç Topluluğu).
- **Tesisler:** İzmit, İzmir, Kırıkkale, Batman rafinerileri; Kırıkkale GES (~58 MWac); grup şirketi Entek (enerji).
- **İç müşteriler:** Rafineri müdürleri ve teknik müdürler (Startup komitesi raporları), Bakım/Güvenilirlik,
  Muayene, Enstrüman/Elektrik, Proses, İSG/TÇM, Yenilenebilir Enerji, BT & Siber Güvenlik, Enerji Piyasaları, Strateji.
- **Programlar/kanallar:** Tüpraş Startup Challenge ("Enerjimiz Geleceğe"), Open Horizons (H+H Labs, Gulsine),
  Tüpraş Ventures bülteni, Demo Day / PoC sunumları, Koç yatırımları (ör. Khenda Vision), Vlabs/Letven portföyü.

## 2. Funnel (bir startup'ın Tüpraş'taki yolculuğu)

Tarama → ilk görüşme → NDA (Tüpraş şablonu, mutual) → teknik değerlendirme + **BT Port siber güvenlik
analizi** → **KoçDiligence onboarding** (kurumsal belgeler, nihai faydalanıcı) → PoC/Demo Agreement
(hukuk revizyonu) → rafineri imzaları, OLUR, PO/SRM → saha kurulumu (gümrük, montaj) → değerlendirme
anketi / KPI → PoC sunumu (Demo Day) → **yaygınlaştırma go/no-go**.

Tipik PoC bütçesi: **~10.000–30.000 EUR/USD/GBP** (3D tarama, sensör deneme paketi, AI pilotu).
50K+ deneme paketleri ve sadece-hizmet modelleri zorlanıyor. Ölçek senaryosu büyük olabilir
(ör. 100.000 ölçüm noktası) → birim maliyet ve toplu alım modeli önemli.

## 3. Problem / ihtiyaç alanları (notlardan)

| Alan | Somut ihtiyaç örnekleri |
|------|-------------------------|
| Bakım & güvenilirlik | Kestirimci bakım, kök neden analizi (AI agent), anomali tespiti, ekipman ömür tahmini |
| Muayene & bütünlük | CUI/korozyon izleme, et kalınlığı (UT) sürekli izleme, çatlak büyüme modellemesi, sabit vs mobil prob, kapalı alan/tank iç muayene |
| Proses optimizasyonu | Kapalı çevrim AI optimizasyon, proses simülasyonu, buhar/enerji optimizasyonu |
| Saha operasyonları & İSG | Vana pozisyon izleme, tapa izleme, dijital kilit (yanlış tank açılmasını önleme, iş izni/Enablon), gaz kaçağı tespiti, kamera/video analitiği |
| Robotik & drone | İç mekân drone, Ex sertifikalı robot (yürüyen/paletli), iskele/liftbot, flanş/cıvata robotu, otonom devriye |
| Dijital ikiz & mühendislik verisi | 3D lazer tarama → akıllı dijital ikiz, P&ID etiketleme, drone fotogrametri |
| OT siber güvenlik | Varlık envanteri, PLC/ağ konfigürasyonu, uyum, elektrik altyapısı zafiyet analizi |
| Kurumsal AI | Bakım bilgi asistanı (RAG), doküman AI, agent güvenlik testleri, raporlama agent'ları |
| Enerji & dekarbonizasyon (ikincil) | GES performans analitiği, elektrikli buhar/ısı pompası (165–180 °C), saatlik Kapsam 2 emisyon, su teknolojileri |

## 4. Dersler — Tüpraş'ta startup'ları neyin takıldığı (puanlamanın temeli)

1. **ATEX/IECEx belirleyici.** Sertifikası olan (Aloxy – IECEx kablosuz sensör) sahaya hızlı girdi.
   Sertifikası olmayanlar (3D tarama cihazları ex-proof değil, Liftbot ATEX'siz, tapa izleme çözümü ATEX'siz)
   ek prosedür, sıcak iş izni veya ister dokümanı gerektirdi. "Daha önce Zone 2'de çalıştı" ifadesi
   **sertifika değildir**.
2. **OT verisi dış buluta çıkamaz.** Archimetis ve Grandperspective örneklerinde Tüpraş, sistem logu /
   operasyon verisinin dış buluta aktarılmasını kabul etmedi; tercih **on-prem** (gerekirse Tüpraş onaylı
   uzak masaüstü/VPN ile dış ekip erişimi). Sadece bulut / on-prem istemeyen (UptimeAI) çözümler uzun
   BT mimari döngüsüne girdi. Veri pseudonymize edilse bile "Data Upload" kapalı tutulmak isteniyor.
3. **Veri lokasyonu:** AB dışı bulut merkezi uyum problemi. AWS UK/İrlanda, Azure-native gibi mimariler
   tek tek siber güvenlik analizinden geçiyor. LLM servisleri bulutta ise ayrıca değerlendiriliyor.
4. **Haberleşme:** BT WirelessHART'ı tercih ediyor; pil boyutu için LoRaWAN isteniyor. Gateway kapsaması,
   dış çeperde sinyal kaybı, handover, eSIM kopmaları ve **pil ömrü** (6 ayda biten pil = veri kopukluğu)
   gerçek sorunlar.
5. **Entegrasyon:** Enablon (İSG/iş izni), SAP S/4HANA, PHD (historian), CMMS, API/MQTT/HTTP. API sunmayan
   kapalı platformlar zorlanıyor.
6. **Onboarding riski:** KoçDiligence şeffaf olmayan sahiplik / eksik kurumsal belge durumunda "yüksek risk"
   işaretliyor (nihai ret değil ama süreci haftalarca uzatıyor). Sicil, nihai faydalanıcı ve yaptırım
   kontrolü önceden yapılmalı.
7. **Lojistik:** Donanım ithalatında gümrük (HS kodu, bedelsiz ithalat), ~12 hafta üretim termini,
   kargo/aracı sorunları PoC'yi aylarca geciktirdi. **Türkiye'de partner/servis** (ör. yerel tarama
   firması) büyük avantaj.
8. **Değer kanıtı:** Başarı kriteri (RMSE/MAE/MAPE, doğruluk, pil ömrü, veri sürekliliği), ROI ve
   yaygınlaştırma senaryosu PoC başında netleşmeli. Pazarlama iddiaları (analist raporu, ödül) KPI değildir.
9. **Somut problem eşleşmesi:** Teknolojisi ilginç ama Tüpraş'ta net problemi olmayan çözümler
   (ör. optik kimliklendirme) teknik ekipte karşılık bulmakta zorlandı. Önce problem, sonra çözüm.
10. **Olgunluk:** Erken aşama, farklı altyapı gerektiren teknolojiler (ör. FO su arıtma) mevcut tesislere
    uyum açısından düşük puan aldı. Mevcut tesise "retrofit" edilebilirlik önemli.

## 5. İdeal startup profili (özet)

- B2B endüstriyel ürün (yazılım ve/veya donanım), TRL ≥ 7, ağır sanayi/petrol-gaz referansı.
- Saha donanımında ATEX/IECEx Zone 1/2 sertifikası veya net sertifikasyon yol haritası.
- On-prem veya edge kurulabilen; bulut gerekiyorsa AB veri merkezi, OT verisi dışarı çıkmadan çalışabilen mimari.
- Açık API / standart protokoller (OPC UA, MQTT, WirelessHART), Enablon/SAP/historian entegrasyonuna açık.
- Şeffaf şirket yapısı, sağlam yatırımcılar (tercihen enerji/endüstri CVC), son 12 ayda pozitif sinyaller.
- 10–30K bütçeyle anlamlı PoC kurgulayabilen; ölçeklenebilir birim fiyat.
- Tercihen Türkiye/bölgede partner veya servis kabiliyeti.
