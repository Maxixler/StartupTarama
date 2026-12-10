# Lakera – Startup One-Pager

**Skor: 92.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.lakera.ai
- **Ülke / kuruluş:** İsviçre / 2021
- **Çalışan:** 40-70  |  **Tip:** startup
- **Alan:** bilgi-ai – On-Prem Kurumsal LLM / RAG Güvenlik Duvarı (Prompt Injection & Veri Sızıntısı Önleme)
- **TRL:** 9

## Ne yapıyor?

Zürih merkezli Lakera (Lakera Guard), kurum içinde geliştirilen üretken yapay zekâ, RAG doküman asistanları ve otonom AI ajanlarının önüne kendi sunucunuzda Docker konteyneri olarak yerleşerek prompt injection, dolaylı doküman zehirlenmesi ve hassas veri sızıntısını (DLP) <50 ms gecikmeyle engeller.

## Tüpraş için kullanım alanı

- Kurum içi geliştirilen mühendislik/bakım RAG uygulamalarının ve AI ajanlarının prompt injection ve yetkisiz veri sızıntısına karşı korunması
- BT/SRM yapay zekâ güvenlik yönetişimi için standart on-prem LLM güvenlik katmanı oluşturulması

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 4 | Odak alanlarımızdaki 'Kurumsal LLM ve AI agent güvenliği (prompt injection, veri sızıntısı)' başlığının dünyadaki en olgun uzman çözümü. |
| Referans & kanıt | 20 | 4 | Citi Ventures yatırımı ve küresel kurumsal AI güvenlik canlı dağıtımları mevcut. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Tek bir Docker konteyneriyle dakikalar içinde mevcut iç AI servislerinin önüne kurulur. |
| Mimari & veri güvenliği | 15 | 5 | Tamamen air-gapped / self-hosted çalışabilmesi nedeniyle dışarıya tek bayt prompt çıkmaz. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; Gandalf AI güvenlik veri setiyle sürekli güncellenen endüstri lideri motor. |
| Şirket sağlığı & vaat | 10 | 5 | Atomico ve Citi Ventures liderliğinde $30M fonlama, güçlü İsviçre mühendislik ekibi. |
| Ticari uygulanabilirlik | 10 | 5 | Sıfır donanım maliyeti; iç yazılım ve BT güvenlik ekibiyle 2 haftada PoC tamamlanabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – BT/Veri merkezi konteyner güvenlik yazılımı
- **IP / sıcaklık:** Veri merkezi
- **Haberleşme:** Lokal REST / gRPC API
- **Deployment:** on-prem  |  **Veri lokasyonu:** %100 On-Prem / Self-Hosted Docker konteyneri (internet bağlantısı olmadan çalışır)
- **Entegrasyonlar:** OpenAI/Azure/vLLM/Ollama/LangChain/LlamaIndex API ağ geçitleri, SIEM log akışı

## Referanslar

- Citi & Fortune 500 Finans/Sanayi Kuruluşları – satış – kurumsal-siber (kaynak: bağımsız) https://techcrunch.com/2024/07/24/lakera-raises-20m-to-protect-enterprises-from-llm-vulnerabilities/
- checkpoint / Küresel AI Güvenlik Ekosistemi – partner – siber-güvenlik (kaynak: bağımsız) https://www.lakera.ai/

## Finansman ve ticari

- **Toplam fon:** $30M  |  **Son tur:** Series A ($20M, Temmuz 2024)
- **Yatırımcılar:** Atomico, Citi Ventures, Redalpine
- **TR partner:** Doğrudan Zürih kurumsal ekibi  |  **Fiyat bilgisi:** On-prem konteyner PoC lisansı 10–25K EUR bütçe aralığına tam uyumlu

## Kırmızı bayraklar

- 🟡 Türkçe prompt injection ve Türkçe teknik PII/gizli veri kalıplarında yakalama oranı PoC'de kırmızı takım (red-team) senaryolarıyla ölçülmelidir.
- 🟡 Doğrudan saha/OT üretimine değil, kurumsal üretken AI altyapısının güvenliğine yöneliktir; BT Siber Güvenlik ekibiyle ortak yürütülmelidir.

## İlk görüşmede sorulacaklar

- Self-hosted konteyner modunda tehdit imza güncellemeleri çevrimdışı paket olarak hangi sıklıkla veriliyor?
- Türkçe dilindeki dolaylı prompt injection saldırılarında yanlış pozitif (false-positive) oranınız nedir?

## Kaynaklar

- [T1] [Lakera Guard – Real-Time GenAI & RAG Security Platform](https://www.lakera.ai/lakera-guard) 2026-12-10
- [T2] [Lakera raises $20M Series A led by Atomico and Citi Ventures](https://techcrunch.com/2024/07/24/lakera-raises-20m-to-protect-enterprises-from-llm-vulnerabilities/) 2026-12-10
- [T1] [Lakera Swiss AI Security Documentation](https://www.lakera.ai/) 2026-12-10

## Notlar

bilgi-ai altındaki LLM/Agent güvenlik katmanı ihtiyacı için birincil aday.