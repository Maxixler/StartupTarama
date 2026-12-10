# MakinaRocks – Startup One-Pager

**Skor: 96.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.makinarocks.ai
- **Ülke / kuruluş:** Güney Kore / 2017
- **Çalışan:** 100-150  |  **Tip:** scale-up
- **Alan:** bilgi-ai – On-Prem Endüstriyel MLOps, Sektörel Küçük Dil Modeli (SLM) & Bakım Kök Neden Ajanları
- **TRL:** 9

## Ne yapıyor?

Aramco Ventures, GS Caltex (rafineri), SK ve Hyundai yatırımlı MakinaRocks; dış buluta kapalı endüstriyel tesislerin kendi on-prem GPU sunucularında çalışan Runway platformu ile bakım kılavuzları, PLC kodları ve sensör anomalilerini birleştiren sektörel LLM/RAG ve kök-neden ajanları sunar.

## Tüpraş için kullanım alanı

- Dış internete kapalı (air-gapped / on-prem) rafineri ortamında bakım kılavuzları, arıza geçmişi ve iş emirleri üzerinde çalışan güvenli Türkçe/İngilizce teknik bakım yardımcı pilotu (RAG)
- Sensör anomali uyarısı geldiğinde ilgili ekipmanın P&ID, SOP ve geçmiş SAP PM müdahalelerini otomatik özetleyen kök neden ajanı

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | OpenAI/genel bulut LLM'lerinin yasak olduğu kritik rafineri verilerinde tamamen tesis içi çalışan endüstriyel RAG ve ajan mimarisi sunar. |
| Referans & kanıt | 20 | 5 | GS Caltex rafinerisi ve Aramco Ventures ortaklığı doğrudan rafineri geçerliliğini kanıtlıyor. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Standart on-prem Linux/Kubernetes GPU sunucularına konteyner olarak kurulur. |
| Mimari & veri güvenliği | 15 | 5 | Air-gapped / sıfır dış API çağrısı mimarisi kurum bilgi güvenliği kurallarıyla %100 örtüşür. |
| Teknoloji olgunluğu | 10 | 4 | TRL 8-9; Runway MLOps olgun, endüstriyel SLM/ajan modülleri aktif sahada. |
| Şirket sağlığı & vaat | 10 | 5 | Aramco, SK, GS ve Hyundai gibi dev stratejik sanayi ortaklarıyla güçlü sermaye yapısı ve CVC eş-yatırım potansiyeli. |
| Ticari uygulanabilirlik | 10 | 4 | Konteyner dağıtımı sayesinde gümrük/donanım gecikmesi olmadan yazılımsal PoC başlatılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Veri merkezi içi on-prem yazılım platformu
- **IP / sıcaklık:** Veri merkezi GPU sunucusu
- **Haberleşme:** Kurumsal Intranet / REST API / Kubernetes
- **Deployment:** on-prem  |  **Veri lokasyonu:** %100 Müşteri veri merkezi içi (Kubernetes tabanlı air-gapped kurulum destekli)
- **Entegrasyonlar:** SAP PM, OSIsoft PI, SharePoint, PDF teknik kılavuzlar, PLC/SCADA logları

## Referanslar

- GS Caltex (Petrol Rafinerisi) & SK Energy – satış – rafineri (kaynak: müşteri) https://www.makinarocks.ai/en/
- Aramco Ventures Stratejik Yatırım & Endüstriyel AI İşbirliği – partner – oil-gas (kaynak: bağımsız) https://www.makinarocks.ai/en/news/
- Hyundai & Samsung Heavy Industries – satış – ağır-sanayi (kaynak: müşteri) https://www.makinarocks.ai/en/

## Finansman ve ticari

- **Toplam fon:** $34M+  |  **Son tur:** Series B Uzatma (2024, Aramco Ventures & SK)
- **Yatırımcılar:** Aramco Ventures, GS, SK Telecom, Hyundai Motor Group, Applied Ventures
- **TR partner:** Doğrudan küresel kurumsal ekip (uzaktan/konteynerize on-prem kurulum)  |  **Fiyat bilgisi:** Tek kullanım senaryolu 6 haftalık on-prem RAG/anomali PoC lisansı 20–30K EUR aralığında müzakere edilebilir

## Kırmızı bayraklar

- 🟡 Türkçe teknik bakım jargonu ve Türkçe/İngilizce karma SAP iş emirleri üzerindeki RAG erişim (retrieval) kalitesi PoC'de mutlaka test edilmelidir.
- 🟡 Saat farkı ve Türkiye'de yerel entegratör bulunmaması nedeniyle destek SLA koşulları netleştirilmelidir.

## İlk görüşmede sorulacaklar

- On-prem kurulum için minimum GPU donanım gereksinimi (ör. 2x L40S veya A100) nedir?
- Türkçe yazılmış geçmiş SAP bakım notları ile İngilizce OEM PDF kılavuzları arasında çapraz dil (cross-lingual) RAG doğruluğunuz ne seviyede?

## Kaynaklar

- [T1] [MakinaRocks – Industrial AI & On-Premise Runway Platform](https://www.makinarocks.ai/en/) 2026-12-10
- [T1] [MakinaRocks Industrial LLM & Aramco Ventures Investment News](https://www.makinarocks.ai/en/news/) 2026-12-10
- [T2] [CB Insights Global AI 100 – Industrial AI Category](https://www.cbinsights.com/research/report/ai-100-2023/) 2026-12-10

## Notlar

Hem Kurumsal Bilgi AI (bilgi-ai) PoC hem de CVC izleme radarı için güçlü aday.