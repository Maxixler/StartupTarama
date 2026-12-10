# H2SITE – Startup One-Pager

**Skor: 87.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://h2site.eu
- **Ülke / kuruluş:** İspanya / 2020
- **Çalışan:** 50-90  |  **Tip:** startup
- **Alan:** enerji-dekarb – Paladyum Alaşımlı Membran Reaktörlerle Rafineri Off-Gas H₂ Geri Kazanımı & Amonyak Parçalama
- **TRL:** 8

## Ne yapıyor?

Tecnalia & Eindhoven Üniversitesi spin-off'u olan ve Equinor Ventures, Breakthrough Energy, Hy24 ile ENGIE yatırımı alan H2SITE; paladyum-gümüş alaşımlı seçici membran reaktörleriyle hem rafineri yakıt gazı (off-gas/purge) akışlarındaki seyreltik hidrojeni yüksek saflıkta geri kazanır hem de yeşil amonyak/metanolü düşük sıcaklıkta H₂'ye parçalar.

## Tüpraş için kullanım alanı

- Rafineri fuel-gas şebekesine yakılan düşük konsantrasyonlu (%10–50 H₂) purge/off-gas akışlarından hidrojenin PSA'ya göre daha kompakt membranla geri kazanılıp hidro-işleme ünitelerine döndürülmesi
- Tüpraş Ventures CVC temiz hidrojen & membran ayırma eş-yatırım takibi (Equinor/Hy24/Breakthrough sendikasyonu)

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Rafineride zaten üretilmiş ama yakıt gazına karışan hidrojeni geri kazanmak, sıfırdan elektrolizör kurmaktan çok daha düşük maliyetli bir hidrojen kaynağıdır. |
| Referans & kanıt | 20 | 4 | Equinor, ENGIE, Hy24 ve Breakthrough Energy tarafından teknik due-diligence'tan geçip Ocak 2025'te €36M yatırım aldı. |
| Saha uygunluğu (ATEX vb.) | 15 | 4 | ATEX/PED uyumlu skid tasarımı mevcut; ancak paladyum membranların rafineri gazındaki H₂S (kükürt) zehirlenmesine karşı ön arıtma hassasiyeti kritiktir. |
| Mimari & veri güvenliği | 15 | 5 | Standart PLC/DCS kontrolü; harici bulut bağımlılığı yok. |
| Teknoloji olgunluğu | 10 | 4 | TRL 8; İspanya'da dünyada tek ölçekli paladyum membran üretim fabrikası devrede. |
| Şirket sağlığı & vaat | 10 | 5 | Ocak 2025 Series B ile güçlü bilanço ve birinci sınıf enerji CVC sendikasyonu. |
| Ticari uygulanabilirlik | 10 | 3 | Fiziksel proses skidi 30K EUR PoC bütçesini aşar; gaz numunesi/kompozisyon simülasyonu + Tüpraş Ventures CVC incelemesi olarak çift kulvarda değerlendirilmelidir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Var – ATEX & PED (Basınçlı Ekipmanlar Direktifi) sertifikalı konteynerize hidrojen membran skidi
- **IP / sıcaklık:** Dış saha konteyner proses ünitesi (300°C–450°C membran çalışma sıcaklığı)
- **Haberleşme:** PLC / DCS Profinet, Modbus TCP, OPC UA
- **Deployment:** on-prem  |  **Veri lokasyonu:** Tesis içi standart proses PLC kontrolü
- **Entegrasyonlar:** Rafineri hidrojen / fuel-gas hatları ve DCS güvenlik kilitlemeleri (ESD)

## Referanslar

- ENGIE & Avrupa Hidrojen Dağıtım/Endüstriyel Pilotları – pilot – enerji-gaz (kaynak: müşteri) https://h2site.eu/projects/
- Hy24, Breakthrough Energy & Equinor Ventures €36M Series B (Ocak 2025) – partner – hidrojen-cvc (kaynak: bağımsız) https://h2site.eu/news/

## Finansman ve ticari

- **Toplam fon:** €50M+  |  **Son tur:** Series B (€36M, Ocak 2025)
- **Yatırımcılar:** Hy24, Breakthrough Energy Ventures, Equinor Ventures, ENGIE New Ventures, Suma Capital
- **TR partner:** İspanya Bilbao üretim tesisinden Avrupa/Akdeniz sevkiyatı  |  **Fiyat bilgisi:** Endüstriyel membran skidi CAPEX gerektirir; ilk aşama rafineri off-gas kompozisyonu (H₂S/CO toleransı) üzerinden laboratuvar/mühendislik doğrulama çalışmasıdır

## Kırmızı bayraklar

- 🟡 Paladyum alaşımlı membranlar ppm düzeyindeki H₂S, klor ve doymamış olefinlere karşı hassastır; rafineri yakıt gazı akışında ön desülfürizasyon (guard bed) maliyeti hesaba katılmalıdır.
- 🟡 Saha proses skidi PoC tavanını aşacağından ilk adım mühendislik fizibilitesi olarak kurgulanmalıdır.

## İlk görüşmede sorulacaklar

- Rafineri purge/off-gas akışlarında paladyum membranlarınızın tolere edebildiği maksimum H₂S, CO ve C2+ hidrokarbon ppm limitleri nelerdir?
- Klasik PSA ve polimer membranlara (Air Liquide/Prism vb.) kıyasla %25–40 H₂ içeren akışlarda geri kazanım verimi ve CAPEX farkınız nedir?

## Kaynaklar

- [T1] [H2SITE – Palladium Membrane Reactors for Hydrogen Separation & Ammonia Cracking](https://h2site.eu/) 2026-12-10
- [T1] [H2SITE Industrial Hydrogen Recovery & Cracking Projects](https://h2site.eu/projects/) 2026-12-10
- [T2] [H2SITE raises €36m Series B backed by Hy24, Breakthrough Energy and Equinor](https://www.hydrogeninsight.com/) 2026-12-10

## Notlar

Hem Rafineri Hidrojen Geri Kazanımı hem de Tüpraş Ventures CVC sendikasyon kalitesi açısından çok yüksek puanlı aday.