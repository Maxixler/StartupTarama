# Dragos – Startup One-Pager

**Skor: 96.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.dragos.com
- **Ülke / kuruluş:** ABD / 2016
- **Çalışan:** 500+  |  **Tip:** scale-up
- **Alan:** ot-siber – Rafineri & Enerji ICS/OT Tehdit İstihbaratı, Pasif Ağ Görünürlüğü & Olay Müdahale
- **TRL:** 9

## Ne yapıyor?

Aramco Ventures ve Koch yatırımlı Dragos; petrol rafinerileri, petrokimya ve elektrik şebekelerindeki DCS/SIS/PLC protokollerini %100 pasif ağ sensörleriyle izleyen, TRISIS/Pipedream gibi endüstriyel saldırı gruplarına özgü davranışsal tehdit tespitini tamamen air-gapped on-prem sunucuda çalıştıran lider ICS siber güvenlik platformudur.

## Tüpraş için kullanım alanı

- Rafineri DCS ve Emniyet Enstrümanlı Sistem (SIS - Triconex vb.) ağlarında pasif derin protokol analizi ve hedefli OT saldırı tespiti
- Claroty ve Nozomi ile birlikte kurumsal OT görünürlük / SOC playbook mimari kıyaslaması

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Rafineri güvenlik enstrüman sistemlerine (SIS) yönelik TRISIS saldırısını analiz eden ekip tarafından kurulduğu için rafineri OT protokol derinliği en üst düzeydedir. |
| Referans & kanıt | 20 | 5 | Saudi Aramco ve küresel petrol/gaz devlerinde standart referans. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | %100 pasif SPAN/TAP dinleme; DCS döngüsüne hiçbir risk oluşturmaz. |
| Mimari & veri güvenliği | 15 | 5 | Tam air-gapped on-prem tasarım ve çevrimdışı tehdit istihbarat paketi (Knowledge Pack) yükleme desteği. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; küresel ICS siber güvenlik standardı. |
| Şirket sağlığı & vaat | 10 | 5 | 440M$+ yatırım, Unicorn değerleme (CVC yatırımı için geç evre, stratejik tedarikçi kulvarı). |
| Ticari uygulanabilirlik | 10 | 3 | Yıllık kurumsal lisans maliyeti yüksektir; Claroty ile TCO ve yerel Türkiye destek kapasitesi sıkı kıyaslanmalıdır. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Kontrol odası / OT sunucu odası SPAN portuna bağlanan pasif ağ donanımı
- **IP / sıcaklık:** 19-inç sunucu kabini / Endüstriyel DIN-ray sensör
- **Haberleşme:** Pasif SPAN / Optik Network TAP (üretim ağına sıfır paket enjeksiyonu)
- **Deployment:** on-prem  |  **Veri lokasyonu:** %100 Air-Gapped / On-Prem Dragos SiteStore ve Merkez Sunucu
- **Entegrasyonlar:** Splunk, IBM QRadar, Microsoft Sentinel (veri diyodu üzerinden syslog/CEF), ServiceNow, firewall'lar

## Referanslar

- Saudi Aramco (Stratejik Yatırımcı & Rafineri Dağıtımı) – satış – oil-gas (kaynak: bağımsız) https://www.dragos.com/industries/oil-and-gas/
- Küresel Rafineri, Boru Hattı & Elektrik İletim Operatörleri – satış – oil-gas (kaynak: müşteri) https://www.dragos.com/

## Finansman ve ticari

- **Toplam fon:** $440M+  |  **Son tur:** Series D Uzatma ($74M, Eylül 2023)
- **Yatırımcılar:** Aramco Ventures, Koch Disruptive Technologies, BlackRock, Rockwell Automation, WestCap
- **TR partner:** Küresel EMEA ekibi ve bölgesel MSSP/SOC ortakları  |  **Fiyat bilgisi:** Kurumsal lisans yüksek bütçelidir; tek ünite PCAP/SPAN aynalama üzerinden 3-4 haftalık teknik PoV değerlendirmesi talep edilmelidir

## Kırmızı bayraklar

- 🟡 Yıllık abonelik ve tehdit istihbarat (WorldView) lisans maliyeti rakiplerine göre üst segmenttedir.
- 🟡 Türkiye içi yerleşik mühendis ve Türkçe SOC entegrasyon desteği Claroty/Nozomi ile karşılaştırılmalıdır.

## İlk görüşmede sorulacaklar

- Kayıtlı örnek rafineri OT ağ trafiği (PCAP) veya tek bir SPAN portu üzerinden bedelsiz/düşük bütçeli (<25K EUR) karşılaştırmalı PoV sunuyor musunuz?
- Türkiye'de sertifikalı yerel kurulum ve 7/24 olay müdahale ortağınız bulunuyor mu?

## Kaynaklar

- [T1] [Dragos OT Cybersecurity for Oil & Gas and Refining](https://www.dragos.com/industries/oil-and-gas/) 2026-12-10
- [T1] [Dragos Platform – On-Premise Passive ICS Asset Visibility & Threat Detection](https://www.dragos.com/platform/) 2026-12-10
- [T2] [Dragos raises $74M Series D extension backed by Aramco Ventures](https://www.securityweek.com/dragos-raises-74-million-in-series-d-extension/) 2026-12-10

## Notlar

Claroty ile yan yana OT siber güvenlik mimari kıyaslaması için eklendi.