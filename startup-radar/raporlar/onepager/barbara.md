# Barbara – Startup One-Pager

**Skor: 88.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.barbara.tech
- **Ülke / kuruluş:** İspanya / 2017
- **Çalışan:** 30-50  |  **Tip:** startup
- **Alan:** gomulu-edge – IEC 62443 Siber Güvenli Endüstriyel Edge AI İşletim Sistemi & OT Ağ Geçidi Orkestrasyonu
- **TRL:** 9

## Ne yapıyor?

Madrid merkezli ve enerji devi Iberdrola (Perseo) yatırımı olan Barbara; rafineri, şalt sahası, GES ve su arıtma tesislerindeki saha uç cihazlarında (edge gateway) gerçek zamanlı yapay zekâ ve veri toplama konteynerlerini IEC 62443-4-2 siber güvenlik standardında merkezi olarak yöneten Edge OS platformudur.

## Tüpraş için kullanım alanı

- Farklı rafineri ve GES sahalarına dağıtılan endüstriyel edge kutularının ve üzerindeki AI modellerinin tek merkezden siber güvenli (IEC 62443) yönetimi
- Eski PLC/Modbus/OPC UA saha protokollerinden veri toplayıp ağ kesintisinde veri kaybetmeden (store-and-forward) lokal çıkarım çalıştırma

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 4 | Sahada çoğalan görüntü işleme ve IIoT edge kutularının yama/model yönetimini standartlaştıran stratejik altyapı katmanı. |
| Referans & kanıt | 20 | 4 | Iberdrola ve İspanyol rafineri/enerji sektöründe saha kurulumları doğrulanmış. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Türkiye'de halihazırda satılan standart ATEX Zone 2 endüstriyel PC'lere kurulabildiği için özel donanım ithalatı gerektirmez. |
| Mimari & veri güvenliği | 15 | 5 | IEC 62443-4-2 siber güvenlik mimarisi ve %100 on-prem yönetim sunucusu ile OT güvenlik kurallarına tam uyumlu. |
| Teknoloji olgunluğu | 10 | 4 | TRL 9; kritik elektrik şebekelerinde üretimde. |
| Şirket sağlığı & vaat | 10 | 4 | Iberdrola CVC desteği ve 2024 Series A yatırımıyla sağlıklı büyüme. |
| Ticari uygulanabilirlik | 10 | 5 | Gümrük riski olmadan mevcut yerel IPC donanımı üstünde düşük maliyetli PoC yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Teyit edilmedi – Donanım-bağımsız Edge OS yazılımı; Advantech, Siemens, Moxa gibi ATEX Zone 2 sertifikalı endüstriyel IPC/gateway donanımları üzerinde çalışır
- **IP / sıcaklık:** Seçilen endüstriyel DIN-ray IPC donanımına bağlı (-40°C ile +70°C)
- **Haberleşme:** OPC UA, Modbus, MQTT, IEC 61850, 4G/5G, Ethernet
- **Deployment:** on-prem  |  **Veri lokasyonu:** %100 On-Prem yönetim konsolu (Barbara Panel On-Prem) + saha edge düğümleri
- **Entegrasyonlar:** OSIsoft PI, SAP, Docker/OCI konteynerler, Moxa/Advantech/Siemens IPC, MQTT/Kafka

## Referanslar

- Iberdrola (Şalt Sahaları & Yenilenebilir Enerji Tesisleri) – satış – enerji (kaynak: müşteri) https://www.barbara.tech/case-studies
- Moeve / Cepsa (İspanya Petrol Rafinerisi & Kimya Pilotları) – pilot – rafineri (kaynak: müşteri) https://www.barbara.tech/

## Finansman ve ticari

- **Toplam fon:** €6M+  |  **Son tur:** Series A (Mayıs 2024, Iberdrola Perseo & Caixa Capital)
- **Yatırımcılar:** Iberdrola Perseo, Caixa Capital Risc, GoHub Ventures
- **TR partner:** Doğrudan İspanya ekibi (standart Moxa/Advantech donanımları Türkiye'den temin edilebilir — gümrük engeli yok)  |  **Fiyat bilgisi:** 3–5 edge düğümlük on-prem PoC yazılım paketi 10–18K EUR aralığında

## Kırmızı bayraklar

- 🟡 Tek başına bir son kullanıcı iş problemi çözmez; üzerinde koşacak bir kestirimci bakım veya görüntü AI senaryosuyla birlikte PoC kurgulanmalıdır.
- 🟡 GPU hızlandırmalı (NVIDIA Jetson) uç cihazlardaki konteyner performans yükü doğrulanmalıdır.

## İlk görüşmede sorulacaklar

- Tamamen internete kapalı (air-gapped) OT DMZ ortamında Barbara yönetim sunucusu dış lisans sunucusuna ihtiyaç duymadan çalışıyor mu?
- Mevcut Moxa ve Advantech ATEX Zone 2 IPC modelleriyle resmi donanım uyumluluk listeniz var mı?

## Kaynaklar

- [T1] [Barbara – Cybersecure Edge AI Orchestration for Critical Infrastructure](https://www.barbara.tech/) 2026-12-10
- [T1] [Barbara Industrial & Energy Utility Deployments (Iberdrola)](https://www.barbara.tech/case-studies) 2026-12-10
- [T2] [Barbara secures Series A funding backed by Iberdrola](https://eu-startups.com/2024/05/madrid-based-barbara-secures-funding-to-bring-edge-ai-to-critical-industries/) 2026-12-10

## Notlar

Gömülü Sistemler & Edge Donanım (gomulu-edge) alanında gümrük engelsiz güçlü yazılım/orkestrasyon adayı.