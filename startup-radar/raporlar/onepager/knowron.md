# Knowron – Startup One-Pager

**Skor: 82.0/100 – Öncelikli**  |  Güven: orta  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.knowron.com
- **Ülke / kuruluş:** Almanya / 2021
- **Çalışan:** 15-30  |  **Tip:** startup
- **Alan:** bilgi-ai – Saha Bakım Teknisyeni Sesli/Metin RAG Yardımcı Pilotu & Dijital SOP Rehberi
- **TRL:** 8

## Ne yapıyor?

Münih merkezli Knowron, endüstriyel bakım teknisyenlerinin sahada tablet veya telefon üzerinden doğal dille soru sorup binlerce sayfalık OEM kılavuzu, elektrik şeması ve geçmiş CMMS arıza kayıtlarından sayfa referanslı yanıt ve adım adım arıza giderme listesi almasını sağlayan AI yardımcı pilotudur.

## Tüpraş için kullanım alanı

- Bakım teknisyenlerinin türbin, pompa ve enstrüman arızalarında yüzlerce PDF kılavuz karıştırmak yerine kaynak sayfa gösterimli anlık çözüm alması
- Yeni işe başlayan saha teknisyenlerinin kurumsal bakım hafızasına hızlı adaptasyonu

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Bakım dokümanlarından kaynaklı RAG ve teknisyen karar destek ihtiyacına doğrudan odaklanıyor. |
| Referans & kanıt | 20 | 3 | Avrupa makine/saha servis referansları mevcut ancak doğrudan büyük petrol rafinerisi referansı ilk görüşmede teyit edilmeli. |
| Saha uygunluğu (ATEX vb.) | 15 | 4 | Ağ bağlantısının zayıf olduğu üniteler için mobil çevrimdışı doküman erişimi sunması saha açısından değerli. |
| Mimari & veri güvenliği | 15 | 4 | Alman GDPR/veri gizliliği standartlarında; tamamen dış API'siz lokal LLM modu teyit edilmelidir. |
| Teknoloji olgunluğu | 10 | 4 | TRL 8; sahada aktif kullanılan mobil ve web uygulaması. |
| Şirket sağlığı & vaat | 10 | 4 | 2024'te taze tohum yatırım aldı; çevik ve PoC'ye hızlı yanıt verebilecek aşamada. |
| Ticari uygulanabilirlik | 10 | 5 | 10–20K EUR bütçeyle 4 haftada seçili bir ekipman grubu (ör. santrifüj pompalar) üzerinde hızlı PoC yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Yazılım uygulaması; Zone 1/2 sahada kullanılacaksa kurumun mevcut ATEX sertifikalı tablet/telefonlarında çalışır
- **IP / sıcaklık:** Yazılım (iOS/Android/Web — çevrimdışı önbellek destekli)
- **Haberleşme:** HTTPS / Kurumsal Wi-Fi veya Özel 5G
- **Deployment:** hibrit  |  **Veri lokasyonu:** AB (Almanya) tek kiracılı izole sunucu veya on-prem/özel LLM bağlantısı
- **Entegrasyonlar:** SAP PM, SharePoint, PDF/Word/CAD doküman havuzları, REST API

## Referanslar

- Avrupa Enerji, Makine & Saha Servis Ekipleri – satış – endüstriyel-bakım (kaynak: müşteri) https://www.knowron.com/
- Redalpine Liderliğinde €5M+ Tohum Yatırımı (Nisan 2024) – partner – venture (kaynak: bağımsız) https://tech.eu/2024/04/09/knowron-raises-5m-to-empower-industrial-workers-with-ai-powered-personal-assistant/

## Finansman ve ticari

- **Toplam fon:** €5.5M  |  **Son tur:** Seed (€5M, Nisan 2024)
- **Yatırımcılar:** Redalpine, Prototype Capital
- **TR partner:** Doğrudan Münih ekibi  |  **Fiyat bilgisi:** 20–30 bakım teknisyenlik 6 haftalık PoC paketi 10–18K EUR bütçe aralığına çok uygun

## Kırmızı bayraklar

- 🟡 Arka planda üçüncü taraf ABD bulut LLM API'si (OpenAI vb.) kullanılıp kullanılmadığı kontrol edilmeli; yalnızca lokal/izole model kabul edilmelidir.
- 🟡 Karmaşık P&ID ve elektrik tek-hat şemalarındaki görsel tabloları okuma (multimodal RAG) kabiliyeti doğrulanmalıdır.

## İlk görüşmede sorulacaklar

- Hiçbir dış LLM sağlayıcısına veri göndermeden tamamen kendi on-prem/VPC açık ağırlıklı modelimizle çalışabiliyor mu?
- Türkçe sesli/yazılı teknisyen sorularını İngilizce teknik PDF kılavuzlarıyla eşleştirebiliyor mu?

## Kaynaklar

- [T1] [Product - AI Agents for Industrial Workers | KNOWRON](https://www.knowron.com/product) 2026-12-26
- [T1] [Technology | KNOWRON](https://www.knowron.com/technology) 2026-12-26
- [T1] [Trust Center & Security | KNOWRON](https://www.knowron.com/trust-center) 2026-12-26
- [T2] [Tech.eu - KNOWRON Raises EUR 5M](https://tech.eu/2024/04/09/knowron-raises-5m-to-empower-industrial-workers-with-ai-powered-personal-assistant/) 2024-04-09

## Notlar

Hızlı ve düşük bütçeli Saha Bakım RAG PoC adayı.