# Percepto – Startup One-Pager

**Skor: 72.0/100 – İzle**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://percepto.com
- **Ülke / kuruluş:** ABD / İsrail / 2014
- **Çalışan:** 150-250  |  **Tip:** Scale-up
- **Alan:** robotik-drone – Otonom Drone-in-a-Box (Percepto Air) & Görsel/Termal/OGI Rafineri Denetim AI Platformu (AIM)
- **TRL:** TRL 9

## Ne yapıyor?

Percepto, rafineri ve petrokimya tesislerinde 7/24 sahada konuşlu otonom Drone-in-a-Box (Percepto Air Max / OGI) istasyonları ve AIM görsel/termal AI yazılımıyla tank sahalarını, boru hatlarını, flare bacalarını ve çevre güvenliğini insan müdahalesiz denetler.

## Tüpraş için kullanım alanı

- Geniş tank sahaları, boru koridorları, iskele/liman hatları ve Kırıkkale GES sahasında otonom Drone-in-a-Box ile günlük termal, görsel ve gaz kaçağı (OGI) devriyesi
- Fırtına, deprem veya acil durum sonrası üniteye insan sokmadan ilk 5 dakikada otonom durum tespiti
- Sabit kamera, robot ve drone verilerini tek bir görsel AI denetim platformunda (AIM) birleştirme

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 4 | Tank sahaları, boru koridorları ve GES sahasında otonom havadan termal/OGI denetim için güçlü bir senaryosu vardır. |
| Referans & kanıt | 20 | 5 | Delek US rafinerilerinde ve Koch tesislerinde gerçek ticari kullanımı ve yatırımı kanıtlıdır. |
| Saha uygunluğu (ATEX vb.) | 15 | 2 | ATEX sertifikası yoktur; yalnızca Zone dışı konuşlandırma ve uzaktan optik zoom/OGI ile çalışabilir. |
| Mimari & veri güvenliği | 15 | 2 | AIM platformunun bulut odaklı olması Tüpraş'ın rafineri görüntülerini dış buluta çıkarmama kuralıyla çelişebilir. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, FAA BVLOS onaylı olgun sistem. |
| Şirket sağlığı & vaat | 10 | 5 | 120M+ USD yatırım ve Koch/Delek desteğiyle çok güçlüdür. |
| Ticari uygulanabilirlik | 10 | 2 | Türkiye'de rafineri üstü otonom uçuş (SHGM/güvenlik) izinleri, gümrük ve 30K EUR PoC bütçe tavanı açısından zorlayıcıdır. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Yok – Drone-in-a-Box istasyonu Zone dışı güvenli alana kurulur ve ünite/tank sahalarını güvenli irtifa/mesafeden (standoff OGI/termal zoom) tarar
- **IP / sıcaklık:** IP55 (Drone) / ağır hava koşullarına dayanıklı baz istasyonu, -20°C .. +45°C
- **Haberleşme:** LTE / 4G / 5G / Wi-Fi
- **Deployment:** Hibrit / Bulut ağırlıklı (AIM platformu bulut tabanlıdır; on-prem/özel kurulum seçenekleri BT ile teyit edilmelidir)  |  **Veri lokasyonu:** ABD / AB bulut (on-prem kısıtı için özel mimari onayı gerekir)
- **Entegrasyonlar:** REST API, SCADA, VMS, SAP PM

## Referanslar

- Delek US Holdings (Tyler ve El Dorado petrol rafinerilerinde otonom BVLOS drone denetimi + yatırımcı) – ticari – petrol-gaz (kaynak: müşteri) https://percepto.co
- Koch Industries / Koch Engineered Solutions (Endüstriyel tesislerde emisyon ve güvenlik izleme + yatırımcı) – ticari – petrol-gaz (kaynak: müşteri) https://percepto.co
- Florida Power & Light (FPL) – ticari – enerji (kaynak: bağımsız) https://percepto.co

## Finansman ve ticari

- **Toplam fon:** 120M+ USD  |  **Son tur:** Series C (67M USD – Koch Disruptive Technologies & Delek US Holdings)
- **Yatırımcılar:** Koch Disruptive Technologies, Delek US Holdings, US Venture Partners, Spider Capital
- **TR partner:** Teyit edilmedi (SHGM otonom/BVLOS uçuş izinleri ve yerel operatör gereksinimi mevcuttur)  |  **Fiyat bilgisi:** Drone-in-a-Box donanım + AIM yazılım paketi genellikle 50K+ USD seviyesindedir; yalnızca AIM yazılımı veya kısa süreli pilot için özel kapsam gerekir

## Kırmızı bayraklar

- 🔴 AIM yazılımının bulut bağımlılığı ve rafineri havadan görüntülerinin dış buluta çıkması Tüpraş BT/güvenlik kurallarına takılabilir
- 🟡 Drone-in-a-Box ithalatı, SHGM/askeri güvenlik uçuş izinleri ve 30K EUR PoC bütçe sınırını aşma riski yüksektir

## İlk görüşmede sorulacaklar

- Percepto AIM platformu internet bağlantısı olmadan %100 Tüpraş on-prem sunucuları üzerinde çalışabiliyor mu?
- Mevcut drone'larımızdan alınan görüntüleri yalnızca AIM yazılımıyla analiz etmek için 15–25K EUR bütçeli bir yazılım PoC'si mümkün mü?
- Türkiye'de SHGM mevzuatına uygun saha kurulum ve bakım partneriniz var mı?

## Kaynaklar

- [T1] [Oil & Gas Autonomous Inspections | Percepto](https://percepto.com/oil-gas/) 2026-12-26
- [T1] [Autonomous Gas Leak Detection System | Percepto](https://percepto.com/autonomous-gas-leak-detection-system/) 2026-12-26
- [T1] [AIM Autonomous Inspection & Monitoring | Percepto](https://percepto.com/aim/) 2026-12-26

## Notlar

Doubt-Driven inceleme sonucunda kritik bulut/uçuş izni bayrağı nedeniyle 'Kısa liste'ye çekildi; donanım yerine yazılım veya Entek GES sahası için değerlendirilebilir.