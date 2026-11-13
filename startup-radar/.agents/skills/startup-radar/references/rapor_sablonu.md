# Rapor Şablonları

## 1. Startup one-pager
`python scripts/radar.py onepager "<ad>"` otomatik üretir (`raporlar/onepager/<slug>.md`).
Bölümler: Kimlik kartı → Ne yapıyor → Tüpraş use case'i → Skor tablosu (gerekçeli) →
Saha & mimari uygunluğu → Referanslar (kaynak türüyle) → Finansman & ekip → Kırmızı bayraklar →
İlk görüşmede sorulacak sorular → Kaynaklar.

"İlk görüşmede sorulacak sorular" bölümünü `acik_sorular` alanına yaz; şu başlıklardan uygun olanları
mutlaka dahil et (Tüpraş'ta tekrar tekrar sorulanlar):
- ATEX/IECEx sertifika no, zone, gaz grubu, T-sınıfı; çalışma sıcaklığı aralığı
- On-prem kurulum mümkün mü? Buluta çıkan veri türleri, veri merkezi ülkesi, saklama/silme politikası
- VPN olmadan entegrasyon / uzak destek modeli
- Haberleşme (WirelessHART / LoRaWAN), gateway kapsaması, pil ömrü ve değişimi
- Entegrasyon: API, OPC UA, MQTT; SAP, Enablon, historian (PHD), CMMS
- Petrol-gaz referansları ve PoC sonuçları (ölçülen KPI'lar)
- PoC kapsamı, süresi, bütçe aralığı, ölçek fiyatlandırması
- Türkiye'de partner/servis, ithalat (HS kodu), teslim süresi
- Kurumsal belgeler / nihai faydalanıcı (onboarding hazırlığı)

## 2. Tarama raporu (Mod A sonu, kullanıcıya sohbet içinde)

```
## <Alan> taraması – <tarih>
Kapsam: <hangi problem/use case> | Arama sayısı: N | Uzun liste: N | Kısa liste: N

| # | Startup | Ülke | Alt alan | Skor | Öneri | Kritik not |
|---|---------|------|----------|------|-------|------------|

Elenenler: <ad – 1 satır gerekçe>, ...
Portföyde zaten olanlar: ...
Önerilen sonraki adım: ...
Dosyalar: raporlar/radar_<tarih>.csv, raporlar/radar_ozet.md
```

## 3. İki haftalık alan one-pager'ı (komite / yönetici)
Notlarda "iki haftada bir, spesifik alanlarda one-pager" planı var. Format:
1. Alanın kısa tanımı ve Tüpraş için neden önemli (2-3 cümle)
2. Teknoloji yaklaşımları (2-4 madde)
3. Öne çıkan 3-5 startup (skor, 1 cümle, referans)
4. Tüpraş'taki mevcut çalışmalar (portföyden, dahili — dış paylaşımda çıkar)
5. Riskler / saha uygunluğu notları
6. Öneri ve sonraki adım
