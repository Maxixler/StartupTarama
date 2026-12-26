# Cenosco – Startup One-Pager

**Skor: 95.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://cenosco.com
- **Ülke / kuruluş:** Hollanda / 2010
- **Çalışan:** 150-250  |  **Tip:** Scale-up (Shell Spin-out)
- **Alan:** ndt-muayene – Risk Tabanlı Muayene (RBI API 581), Varlık Bütünlüğü (IMS) ve SIF/SIL Yönetim Yazılımı
- **TRL:** TRL 9

## Ne yapıyor?

Hollanda Lahey merkezli Cenosco, Shell ile birlikte geliştirip IP haklarını devraldığı IMS (Integrity Management Suite) yazılımıyla rafinerilerde API 581 uyumlu Risk Tabanlı Muayene (RBI), korozyon döngüsü (Corrosion Loop), CUI tahmini ve güvenlik enstrümanlı sistem (SIF/SIL) bütünlüğünü yönetir.

## Tüpraş için kullanım alanı

- 4 rafinerideki (İzmit, İzmir, Kırıkkale, Batman) statik ekipman, borulama ve basınçlı kap muayene planlarının API 581 RBI ve AI destekli korozyon modelleriyle optimizasyonu
- Sahadaki UT/CUI sensörlerinden (Inductosense, Eddyfi, Sensorlink) ve SAP PM'den gelen kalınlık verilerini merkezi bütünlük ikizinde birleştirme
- Çevrimdışı (offline) mobil saha muayene uygulamasıyla duruş (turnaround) muayene raporlamasını hızlandırma

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Shell rafinerilerinin standart RBI ve bütünlük yazılımı olarak Tüpraş Muayene ve Güvenilirlik birimlerinin ihtiyaçlarına tam uyumludur. |
| Referans & kanıt | 20 | 5 | Shell ve Verdantix Green Quadrant raporlarıyla kanıtlanmış lider rafineri referanslarına sahiptir. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Yazılım çözümüdür (ATEX gerekmez); çevrimdışı mobil uygulaması sahadaki Ex tabletlere kurulabilir. |
| Mimari & veri güvenliği | 15 | 4 | ISO 27001/SOC 2 uyumlu; ancak Tüpraş için on-prem veya tek kiracılı (single-tenant) AB/yerel kurulum şartı masaya konulmalıdır. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, 200'den fazla tesiste çalışan olgun platform. |
| Şirket sağlığı & vaat | 10 | 5 | Mart 2025'te Summit Partners liderliğinde yeni büyüme yatırımı almıştır. |
| Ticari uygulanabilirlik | 10 | 4 | Donanım/gümrük engeli olmayan saf yazılım PoC'si olarak 10-30K EUR bütçeyle hızlı başlatılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Kurumsal mühendislik ve bütünlük yazılımı (saha muayene uygulaması ATEX tabletlerde çevrimdışı çalışır)
- **IP / sıcaklık:** Yazılım platformu (Donanım bağımsız)
- **Haberleşme:** HTTPS / REST API / Çevrimdışı mobil senkronizasyon
- **Deployment:** On-prem / Özel Kurumsal Dağıtım veya ISO 27001 / SOC 2 sertifikalı AB (Avrupa) izole bulut  |  **Veri lokasyonu:** Müşteri veri merkezi veya AB (Avrupa) veri merkezi
- **Entegrasyonlar:** SAP S/4HANA & SAP PM (sertifikalı konnektör), OSIsoft PI, NDT kalınlık sensörleri, REST API

## Referanslar

- Shell (Küresel rafineri ve upstream tesislerinde standart IMS/RBI kullanımı) – ticari – petrol-gaz (kaynak: müşteri) https://cenosco.com
- PTTGC, Dangote Refinery ve 50+ ülkede 200+ petrol-gaz/kimya tesisi – ticari – petrol-gaz (kaynak: bağımsız) https://www.verdantix.com

## Finansman ve ticari

- **Toplam fon:** 60M+ EUR  |  **Son tur:** Growth PE / Series B+ (Mart 2025, Summit Partners & Fortino Capital)
- **Yatırımcılar:** Summit Partners, Fortino Capital, Shell (teknoloji kökeni)
- **TR partner:** Hollanda ve Hırvatistan mühendislik merkezlerinden Türkiye'ye doğrudan destek verebiliyor  |  **Fiyat bilgisi:** Tek ünite (ör. 1 kritik proses ünitesi RBI/CUI modülü) 6-8 haftalık yazılım PoC lisansı 15.000–25.000 EUR bandında kurgulanabilir

## Kırmızı bayraklar

- 🟡 Şirket son yıllarda SaaS/bulut modelini öne çıkarıyor; Tüpraş BT kuralları gereği on-prem veya izole kurulum seçeneği sözleşmede netleştirilmelidir
- 🟡 Summit Partners büyüme yatırımı sonrası ölçek aşamasında olduğu için Tüpraş Ventures CVC yatırımı yerine PoC/tedarikçi kulvarına uygundur

## İlk görüşmede sorulacaklar

- IMS PEI (Pressure Equipment Integrity) modülünü dış buluta veri çıkarmadan Tüpraş on-prem ortamında veya izole kurumsal sunucuda çalıştırabiliyor muyuz?
- Mevcut SAP S/4HANA PM ve geçmiş muayene verilerimizle 1 ünitelik RBI pilotunu kaç haftada ayağa kaldırabilirsiniz?
- 1 proses ünitesi kapsamlı 2 aylık PoC lisans ve kurulum bedeli 15.000–25.000 EUR aralığında sunulabiliyor mu?

## Kaynaklar

- [T1] [IMS Software Suite | Cenosco](https://cenosco.com/products) 2026-12-26
- [T1] [Oil & Gas Asset Integrity Software | Cenosco](https://cenosco.com/industries/asset-integrity-management-software-for-oil-and-gas) 2026-12-26
- [T1] [Middle East Refiner Case Study | Cenosco IMS](https://cenosco.com/insights/leading-middle-east-refiner-cuts-costs-with-ims) 2026-12-26

## Notlar

Fiziksel NDT sensörlerinden gelen verileri API 581 RBI kararlarına dönüştüren en güçlü yazılım katmanı.