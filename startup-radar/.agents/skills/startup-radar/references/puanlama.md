# Puanlama Modeli

Ağırlıklar `scripts/radar.py` içindeki `AGIRLIKLAR` ile aynıdır; değiştirirsen ikisini birlikte güncelle.
Her kriter **0–5** puanlanır → ağırlıkla 100 üzerinden toplam skor hesaplanır.

| Kod | Kriter | Ağırlık |
|-----|--------|---------|
| `use_case_uyumu` | Tüpraş problemine / rafineri use case'ine uyum | 20 |
| `referans_kanit` | Referanslar ve bağımsız kanıt (petrol-gaz/ağır sanayi) | 20 |
| `saha_uygunlugu` | Saha koşulları: ATEX/IECEx, çevre, haberleşme, pil | 15 |
| `veri_guvenligi` | Mimari & veri güvenliği: on-prem/hibrit, veri lokasyonu, OT güvenliği | 15 |
| `olgunluk` | Teknoloji olgunluğu (TRL), ürünleşme | 10 |
| `sirket_sagligi` | Şirket sağlığı & gelecek vaadi: fon, yatırımcı, ekip, büyüme | 10 |
| `ticari_uygulanabilirlik` | PoC bütçesi, ölçek fiyatı, TR partner, lojistik, onboarding riski | 10 |

## Puan tanımları

**use_case_uyumu**
- 5: Notlardaki somut bir Tüpraş ihtiyacını doğrudan çözüyor, rafinerideki benzeri kanıtlı.
- 3: Rafineride makul bir kullanım alanı var ama problem sahibi/ölçüt henüz belirsiz.
- 1: Genel amaçlı; rafineri bağlantısı zayıf. 0: Uyum yok.

**referans_kanit**
- 5: ≥2 petrol-gaz/petrokimya müşterisinde **ticari** kullanım, müşteri veya bağımsız kaynakla teyitli.
- 4: 1 teyitli ticari referans veya ≥2 teyitli PoC (major operatör).
- 3: Ağır sanayide referans var ama yalnızca şirket beyanı / case study.
- 2: Pilotlar var, sektör dışı. 1: Referans yok, sadece demo. 0: Olumsuz referans.
- Kural: Bağımsız/müşteri kaynağı yoksa en fazla 3.

**saha_uygunlugu** (yalnız yazılım çözümlerinde "Gerekmez" → OT/saha entegrasyon kolaylığına göre puanla)
- 5: IECEx/ATEX Zone 1 (veya Zone 0) sertifikalı, sertifika numarası doğrulandı; uygun IP/sıcaklık; WirelessHART veya LoRaWAN + uzun pil ömrü.
- 4: Zone 2 sertifikalı veya Zone 1 sertifikası beyan edilmiş ama doğrulanamadı.
- 2: Sertifika süreci devam ediyor / yol haritası var.
- 1: Sertifika yok, yalnızca güvenli alanda kullanılabilir. 0: Saha koşullarına uygun değil.

**veri_guvenligi**
- 5: Tam on-prem/edge kurulum, OT verisi dışarı çıkmıyor, IEC 62443 / ISO 27001, açık API.
- 4: On-prem seçeneği var veya AB'de barındırılan hibrit; OT tek yönlü veri akışı.
- 3: Bulut ama AB veri merkezi ve net veri akış dokümantasyonu.
- 1: Yalnız bulut, AB dışı veya belirsiz lokasyon. 0: Veri güvenliği bilgisi yok / kabul edilemez.

**olgunluk**: 5 = TRL 9 ticari ürün, 4 = TRL 8, 3 = TRL 7 saha pilotu, 2 = TRL 5-6, 1 = prototip, 0 = konsept.

**sirket_sagligi**
- 5: Güçlü yatırımcılar (enerji/endüstri CVC dahil), son 18 ayda tur veya kârlı büyüme, deneyimli ekip, pozitif haber akışı.
- 3: Makul fon/ekip, nötr sinyaller. 1: Zayıf/eski fon, küçülme sinyali. 0: İflas/ciddi risk.

**ticari_uygulanabilirlik**
- 5: 10–30K bandında PoC mümkün, şeffaf ölçek fiyatı, TR/bölge partneri, şeffaf şirket yapısı (KoçDiligence'a hazır).
- 3: PoC bütçesi yüksek veya partner yok ama çözülebilir.
- 1: Ağır lojistik/ithalat engeli, belirsiz sahiplik veya yaptırım riski.

## Öneri eşikleri

| Skor | Öneri |
|------|-------|
| ≥ 75 | **Öncelikli** — ilk görüşme / funnel'a al |
| 60–74 | **Kısa liste** — derin inceleme ve iç problem sahibi eşleştirmesi |
| 45–59 | **İzle** — 3-6 ay sonra tekrar bak |
| < 45 | **Şimdilik ele** |

`radar.py` kırmızı bayraklarda öneriyi bir kademe düşürür (aşağıya bakın).

## Eleme kriterleri (hızlı eleme — biri bile varsa uzun listeden çıkar)

- Şirket aktif değil / web sitesi ölü / son 24 ayda hiçbir sinyal yok.
- B2C veya endüstriyel kullanımla ilgisiz.
- Büyük kurumsal (startup/scale-up değil) — **istisna:** kullanıcı özellikle istediyse (ör. Claroty) "scale-up/kurumsal" etiketiyle tutulur.
- Yalnızca danışmanlık/proje hizmeti, ürün yok.
- Yaptırım listesinde veya yaptırımlı ülke merkezli.

## Kırmızı bayraklar (`kirmizi_bayraklar` alanına yaz)

Öneriyi **bir kademe düşürenler** (kayıtta `"kritik": true`):
- Ex bölgede kullanım iddiası var ama ATEX/IECEx sertifikası yok.
- Yalnız bulut + OT/proses verisi dışarı çıkmak zorunda.
- Şeffaf olmayan sahiplik / nihai faydalanıcı bulunamıyor (KoçDiligence yüksek risk adayı).
- Son 12 ayda işten çıkarma, finansal sıkıntı, dava, ciddi güvenlik ihlali haberi.

Bilgi amaçlı (kritik değil): TR partneri yok, uzun teslim süresi, yalnız şirket beyanına dayalı referanslar,
fiyat bilgisi yok, tek kurucu, çok erken aşama.
