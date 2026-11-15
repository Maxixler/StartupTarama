# Seeq – Startup One-Pager

**Skor: 95.0/100 – Öncelikli**  |  Güven: Yüksek  |  Tarama: 2026-11-14  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.seeq.com
- **Ülke / kuruluş:** ABD / 2013
- **Çalışan:** 250-400  |  **Tip:** Scale-up
- **Alan:** endustriyel-ai – Historian (PI / PHD) Üstü İleri Proses Analitiği, Kestirimci Bakım & Endüstriyel AI Platformu
- **TRL:** TRL 9

## Ne yapıyor?

Seattle merkezli Seeq, rafinerilerdeki mevcut zaman serisi veri tabanlarına (OSIsoft PI, Honeywell PHD, AspenTech IP.21) veriyi kopyalamadan doğrudan bağlanan; proses mühendislerinin koklaşma, katalizör yaşlanması, ısı değiştirici kirlenmesi, anomali tespiti ve emisyon analizlerini kendi başına yapmasını sağlayan endüstriyel analitik ve AI platformudur.

## Tüpraş için kullanım alanı

- Tüpraş rafinerilerindeki mevcut historian (PHD / PI) verileri üzerinde veriyi dışarı taşımadan (in-place connection) ısı değiştirici kirlenme (fouling), fırın koklaşma ve katalizör ömrü tahmini
- Proses ve Bakım mühendisleri için kod yazmadan kök neden analizi (RCA) ve erken anomali tespiti (UptimeAI ve Archimetis'in takıldığı bulut/mimari engeline esnek hibrit/on-prem ajan alternatifi)
- Enerji yoğun ünitelerde buhar, yakıt gazı ve Kapsam 1-2 emisyon optimizasyonu

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Tüpraş'ın kullandığı PHD/historian altyapısına doğrudan bağlanarak proses ve güvenilirlik mühendislerine anında değer üretir. |
| Referans & kanıt | 20 | 5 | Saudi Aramco ve Chevron'un hem yatırımcısı hem de rafineri ölçeğinde müşterisi olduğu en güçlü referanslı platformdur. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Saf yazılım çözümüdür; sahada ATEX veya donanım montajı gerektirmez. |
| Mimari & veri güvenliği | 15 | 4 | Veriyi kopyalamadan yerinde sorgulayan (live connector) mimarisi vardır; ancak tam air-gapped on-prem kurulum seçeneği BT ile doğrulanmalıdır. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9 seviyesinde, küresel rafineri standardı haline gelmiş olgun ürün. |
| Şirket sağlığı & vaat | 10 | 5 | 165M USD fonlama ve Tier-A enerji CVC sendikasyonu ile finansal riski çok düşüktür. |
| Ticari uygulanabilirlik | 10 | 4 | CVC yatırımı için geç aşamadadır (Series D); ancak Açık İnovasyon / PoC tedarikçisi olarak çok güçlüdür. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Kontrol odası / OT-IT DMZ veri analitiği yazılımı (fiziksel saha donanımı yok)
- **IP / sıcaklık:** Yazılım platformu
- **Haberleşme:** OPC UA, OSIsoft PI, Honeywell PHD, SQL, REST API
- **Deployment:** On-prem Remote Agent (veri historian'dan dışarı taşınmadan yerinde sorgulanır) veya müşteri özel sanal bulutu (VPC)  |  **Veri lokasyonu:** Tüpraş içi historian sunucusu / DMZ veya AB veri merkezi
- **Entegrasyonlar:** Honeywell Uniformance PHD, AVEVA/OSIsoft PI, SAP PM, Python/Jupyter (Seeq Data Lab)

## Referanslar

- Saudi Aramco (Kurumsal yayılım anlaşması: koklaşma, korozyon ve katalizör analitiği + Aramco Ventures yatırımı) – ticari – petrol-gaz (kaynak: müşteri) https://www.seeq.com
- Chevron, Shell, Marathon Petroleum ve TotalEnergies rafinerileri – ticari – petrol-gaz (kaynak: bağımsız) https://www.seeq.com

## Finansman ve ticari

- **Toplam fon:** 165M USD  |  **Son tur:** Series D (Ağustos 2024 – 50M USD, Sixth Street, Aramco Ventures, Chevron Technology Ventures)
- **Yatırımcılar:** Aramco Ventures, Chevron Technology Ventures, Sixth Street, Altira Group, Saudi Aramco Energy Ventures
- **TR partner:** Avrupa/EMEA ekibi ve küresel otomasyon partnerleri (Honeywell, AVEVA, Emerson) üzerinden Türkiye desteği mevcut  |  **Fiyat bilgisi:** Belirli sayıda proses mühendisi ve tek ünite historian bağlantılı 6-8 haftalık PoC paketi 20.000–30.000 EUR aralığında yapılandırılabilir

## Kırmızı bayraklar

- 🟡 Seeq Vantage SaaS mimarisinde meta-verilerin buluta çıkıp çıkmadığı BT Port siber güvenlik ekibiyle incelenmeli; %100 on-prem kurulum talep edilmelidir
- 🟡 165M USD Series D aşamasında olduğu için Tüpraş Ventures CVC yatırımı için geç evrededir (yalnızca PoC/Tedarikçi kulvarı)

## İlk görüşmede sorulacaklar

- Tüpraş'ın OT/proses verisinin dış buluta çıkmama kuralı kapsamında Seeq sunucusunu %100 on-prem (rafineri içi sunucuda) çalıştırabiliyor muyuz?
- Honeywell PHD historian sistemimizle hazır konnektörünüzün kurulumu kaç gün sürüyor?
- 10 kullanıcı ve 1 proses ünitesi için 2 aylık PoC lisans bedeliniz 20.000–30.000 EUR aralığında mı?

## Kaynaklar

- [T1] [Seeq Resmi Web Sitesi – Industrial Analytics & AI for Oil & Gas](https://www.seeq.com) 2026-11-14
- [T2] [GeekWire – Seeq 50M USD Series D (Aramco Ventures & Chevron)](https://www.geekwire.com) 2026-11-14
- [T1] [seeq.com RDAP Domain Sicil Kaydı](https://rdap.org/domain/seeq.com) 2026-11-14

## Notlar

Portföydeki UptimeAI ve Archimetis görüşmelerine güçlü, PHD/PI yerel konnektörlü alternatif.