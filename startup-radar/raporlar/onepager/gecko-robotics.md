# Gecko Robotics – Startup One-Pager

**Skor: 89.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-11-13  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.geckorobotics.com
- **Ülke / kuruluş:** ABD / 2013
- **Çalışan:** 350+  |  **Tip:** scale-up
- **Alan:** ndt-muayene – Manyetik tırmanan ultrasonik NDT robotları (TOKA) ve korozyon/cidar kalınlığı dijital ikizi (Cantilever)
- **TRL:** 9

## Ne yapıyor?

Rafineri depolama tankları, basınçlı kaplar, kazanlar ve boru hatlarında iskele kurmadan dikey çelik yüzeylere tırmanarak dakikada binlerce ultrasonik et kalınlığı (UT) ölçümü alan TOKA robotlarını ve Cantilever varlık bütünlüğü yazılımını geliştirir.

## Tüpraş için kullanım alanı

- İzmit/İzmir/Kırıkkale depolama tankları, kolonlar, fırın/kazan boruları ve yüksek basınçlı kaplarda iskele kurmadan hızlı ultrasonik korozyon ve et kalınlığı haritalama
- Portföyde takip edilen Arix Technologies, Eddyfi ve Mistras'a karşı yüksek hızlı robotik NDT + 3B korozyon haritalama alternatifi
- Duruş (turnaround) sürelerini kısaltmak için kritik ekipmanlarda 100 kat daha yoğun ultrasonik veriyle kestirimci ömür analizi

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Tüpraş'ın Arix Technologies, Eddyfi ve Mistras ile aradığı boru/tank/ekipman korozyon ve et kalınlığı NDT muayenesi ihtiyacına tam uyumlu. |
| Referans & kanıt | 20 | 5 | ADNOC, Shell, BP, ExxonMobil ve Chevron gibi dev rafineri operatörlerinde kanıtlanmış saha başarısı. |
| Saha uygunluğu (ATEX vb.) | 15 | 4 | İskele ihtiyacını ortadan kaldırarak İSG riskini düşürür; ancak canlı proses sırasında ATEX Zone 1 uygunluğu teyit edilmelidir. |
| Mimari & veri güvenliği | 15 | 3 | Cantilever yazılımı bulut tabanlı olduğu için Tüpraş'a ham UT verisinin ve raporların yerel (offline/on-prem) teslim edilip edilemeyeceği netleştirilmelidir. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; TOKA 3/4 serisi robotlar küresel ölçekte binlerce muayene gerçekleştirmiş durumda. |
| Şirket sağlığı & vaat | 10 | 5 | 345M$+ yatırım ve 1.25 Milyar $ değerleme ile güçlü mühendislik ve saha servis kapasitesi. |
| Ticari uygulanabilirlik | 10 | 4 | Donanım satışı yerine 'anahtar teslim muayene hizmeti' (robot + operatör ekibi) sunduğu için gümrük/satın alma engeli olmadan tek bir tank veya ünitede 20-30K USD PoC yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Teyit edilmedi – Duruş (turnaround) sırasında gazdan arındırılmış ünitelerde veya tank dış yüzeylerinde yaygın kullanılır; canlı Zone 1/2 Ex sertifikalı model durumu ilk görüşmede teyit edilmelidir.
- **IP / sıcaklık:** IP65+, sıcak yüzeylerde ve dikey/ters çelik yüzeylerde manyetik tutunma
- **Haberleşme:** Kablolu (tethered) yüksek hızlı veri aktarımı ve yerel saha kontrol ünitesi
- **Deployment:** hibrit  |  **Veri lokasyonu:** Saha ölçüm verisi yerel olarak toplanır; Cantilever platformu için on-prem / izole kurumsal dağıtım opsiyonu sorgulanmalı
- **Entegrasyonlar:** SAP PM, Meridium / GE APM, PCMS, 3B CAD ve NDT raporlama formatları

## Referanslar

- ADNOC (Abu Dhabi National Oil Company) – satış – oil-gas (kaynak: müşteri) https://www.geckorobotics.com/
- Shell, BP, Chevron, ExxonMobil, Marathon – satış – oil-gas (kaynak: bağımsız) https://www.spe.org/

## Finansman ve ticari

- **Toplam fon:** $345M+  |  **Son tur:** Series D ($125M – $1.25B değerleme)
- **Yatırımcılar:** Cox Enterprises, Founders Fund, USIT, Y Combinator, XN
- **TR partner:** Orta Doğu (ADNOC/BAE) operasyonları üzerinden Türkiye'ye saha ekibi mobilizasyonu mümkün  |  **Fiyat bilgisi:** Hizmet (Inspection-as-a-Service) modeliyle duruş/tank bazlı günlük veya proje bazlı fiyatlama; ekipman satın alma zorunluluğu yok

## Kırmızı bayraklar

- 🟡 Cantilever analiz platformunun bulut zorunluluğu olup olmadığı ve verinin (tank/ekipman cidar haritalarının) on-prem teslimi SRM açısından teyit edilmelidir.
- 🟡 Canlı ünitede (duruş dışı) çalışacak modellerin ATEX/IECEx sertifika kapsamı netleştirilmelidir.

## İlk görüşmede sorulacaklar

- BAE (ADNOC) bölgesindeki saha ekibinizle Tüpraş İzmit veya İzmir rafinerisinde tek bir depolama tankı / kolon için anahtar teslim PoC maliyeti nedir?
- Cantilever bulut platformunu kullanmadan, toplanan ultrasonik kalınlık haritalarını yerel (on-prem) formatta teslim edebiliyor musunuz?
- Canlı çalışmakta olan (in-service) yüksek sıcaklıklı ve ATEX Zone 2/1 sahalardaki ekipmanlar için hangi TOKA modeliniz sertifikalıdır?

## Kaynaklar

- [T3] [Gecko Robotics – Industrial Inspection Robotics & Cantilever Platform](https://www.geckorobotics.com/) 2026-11-13
- [T2] [Gecko Robotics raises $125M Series D for infrastructure inspection robots](https://www.therobotreport.com/) 2026-11-13
- [T1] [SPE – Robotic Ultrasonic NDT Inspection in Oil & Gas Assets](https://www.spe.org/) 2026-11-13

## Notlar

Portföyde bulunmayan YENİ KEŞİF. NDT/Muayene kategorisinde Arix Technologies (boru korozyon) ve Eddyfi/Mistras'a karşı tank, kazan ve kolon cidar kalınlığı ölçümünde küresel lider alternatif.