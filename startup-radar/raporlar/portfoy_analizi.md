# Portföy Analizi — Ne Yapıyoruz, Kimlerle, Hangi Türde?

> Kaynak: `Notlar_Guncel_…_5.docx` (09.09–12.11.2026) ve `Sirket_Takip_Guncel_2026-11-12.xlsx` (Aksiyonlarım, PoC Aşaması, Değişiklik Günlüğü, Kaynaklar sayfaları).
> Kapsam: ~65 şirket/başlık, 25 PoC satırı.

## 1. Ekibin işi

**Tüpraş Strateji, İnovasyon ve Sürdürülebilirlik → Açık İnovasyon.** Rafineri operasyonlarında değer yaratacak startup ve teknolojileri buluyor, PoC'leri uçtan uca yönetiyor ve rafineri müdürlerine/teknik müdürlere startup komitesi raporu sunuyorsunuz.

```mermaid
flowchart LR
    A[Tarama / Funnel] --> B[İlk görüşme]
    B --> C[NDA]
    C --> D["Teknik + BT Port siber güvenlik analizi"]
    D --> E[KoçDiligence onboarding]
    E --> F["PoC/Demo Agreement + OLUR/PO"]
    F --> G["Saha: gümrük, montaj, test"]
    G --> H["KPI / anket / Demo Day"]
    H --> I{Yaygınlaştırma go/no-go}
```

Yan işler: Tüpraş Ventures bülteni, iki haftada bir alan bazlı one-pager, Tüpraş Startup Challenge / Open Horizons ve departman içi **yapay zekâ kullanım alanları / agent** çalışması (Enerji Piyasaları, Strateji, İnovasyon; PYS 390 "Startup & Technology Intelligence Agent").

## 2. Hangi tür startup'larla ilgileniyorsunuz?

| Kategori | Şirketler | Tipik problem |
|---|---|---|
| **Endüstriyel AI / proses optimizasyonu** | UptimeAI, Archimetis, Imubit, Geminus, Dataiku, DeepCtrls, DeepIQ, Enspi | Kestirimci bakım, kök neden, anomali, kapalı çevrim optimizasyon |
| **Endüstriyel IoT & kablosuz sensör** | Aloxy, AEInnova, Blueit, Liora, CorrosionRADAR, 3-Sci | Manuel vana izleme, titreşim/sızıntı, CUI, su/akış |
| **Gömülü / edge donanım** | RotIoT (dijital kilit), Tapa İzleme | Yanlış tank açılması, iş izni, tapa izleme — ATEX + LoRaWAN/WirelessHART |
| **NDT, muayene & bütünlük** | Eddyfi, Mistras, UT Radar, Arix, Aixima | Et kalınlığı (100.000 nokta ölçeği), çatlak ömür tahmini, sabit vs mobil prob |
| **Robotik & drone** | Flyability, Alerion, Kewazo, ANYbotics, Nexterity, Onna, PECondrone, Mogrobotics, Atlas | Kapalı alan/tank muayenesi, Ex robot, iskele, flanş işleri |
| **Görüntü işleme & video** | Grandperspective, Khenda Vision, Alitheon, Ramblr, Akrofor, T2D2, Dynamic Infrastructure | Kamera tabanlı izleme, sızıntı tespiti, ekipman tanıma |
| **3D tarama & dijital ikiz** | SAMP.AI/ESC, Render-a | Ünite 3D modeli, akıllı dijital ikiz, drone fotogrametri |
| **OT siber güvenlik** | Ironloop, Claroty, Enspi | Varlık envanteri, PLC konfigürasyonu, uyum |
| **Kurumsal AI / agent** | Co-One, contextere, Lyzr, VLABS portföyü | Bakım bilgi asistanı, agent güvenlik testleri, doküman AI |
| **Enerji & dekarbonizasyon** (ikincil) | Enurgen, AtmosZero, Voltfox, Waterwhelm/Watergenics | GES verimi, buhar elektrifikasyonu, Kapsam 2, su |
| Kapsamı belirsiz | Bren, CsPECT ALTUM, Exar, Gulsine, H+H Labs, KHORA, Strobe Power, Ionix, Cyclize, Meta Ganos, Osborne | Bot bunları zenginleştirebilir |

**Profil:** Çoğunluk Avrupa merkezli (BE, ES, UK, DE, CH, FR, NL) ve ABD; birkaç Türk girişimi (Blueit, Khenda, Co-One, Voltfox, VLABS). Tipik PoC bütçesi **10–30K EUR/USD/GBP**.

## 3. Sahada startup'ları zorlayan konular (botun puanlama mantığı bunlardan çıkarıldı)

| # | Ders | Notlardaki örnek |
|---|---|---|
| 1 | **ATEX/IECEx belirleyici** | Aloxy (IECEx) hızlı ilerledi; SAMP tarama cihazları, Kewazo Liftbot, Tapa çözümü ATEX'siz → ek süreç |
| 2 | **OT verisi dış buluta çıkmıyor** | Grandperspective ve Archimetis → on-prem; UptimeAI on-prem istemedi, uzun BT döngüsü |
| 3 | **Veri lokasyonu / bulut** | AWS UK/IE (SAMP), Azure-native (Co-One), bulut LLM (UptimeAI), AB dışı merkez riski |
| 4 | **Haberleşme & pil** | BT WirelessHART, saha LoRaWAN istiyor; RotIoT pil 6 ayda bitiyor; eSIM kopmaları |
| 5 | **Entegrasyon** | Enablon, SAP S/4HANA, PHD historian, CMMS, API/MQTT |
| 6 | **Onboarding riski** | KoçDiligence "yüksek risk": Archimetis, Nexterity (sahiplik ve kurumsal belge) |
| 7 | **Lojistik** | AEInnova kablosu gümrükte aylarca kaldı; ~12 hafta termin; yerel partner (ESC) avantajlı |
| 8 | **Somut problem eşleşmesi** | Alitheon: teknoloji ilginç ama net kullanım senaryosu çıkmadı |
| 9 | **KPI & ROI baştan** | Archimetis RMSE/MAE/MAPE; Enurgen ROI hesabı Türkiye elektrik fiyatıyla yenilendi |

## 4. Bot neye göre tarıyor?

7 kriter (100 puan): Use case uyumu 20 · Referans & bağımsız kanıt 20 · Saha uygunluğu (ATEX) 15 · Mimari & veri güvenliği 15 · Olgunluk 10 · Şirket sağlığı 10 · Ticari uygulanabilirlik 10.
Kritik bayraklar (Ex iddiası var ama sertifika yok, yalnızca bulut + OT verisi, şeffaf olmayan sahiplik, son 12 ayda kriz) öneriyi bir kademe düşürüyor.

## 5. Önerilen ilk taramalar (açık ihtiyaçlarına göre)

1. **Ex sertifikalı robot/drone**: Kewazo (ATEX yok) ve SAMP (ex-proof değil) problemlerine alternatif; ANYbotics karşılaştırması.
2. **Kalıcı et kalınlığı / CUI sensörleri**: Eddyfi, Mistras, UT Radar, 3-Sci, CorrosionRADAR'a 100.000 nokta ölçeğinde maliyet avantajlı rakipler.
3. **On-prem kurulabilen endüstriyel AI (kestirimci bakım / kök neden)**: UptimeAI'ın bulut bağımlılığına alternatifler.
4. **ATEX dijital kilit / LOTO & tapa izleme**: RotIoT ve Tapa PoC'si için sertifikalı alternatifler.
5. **OT siber güvenlik**: Ironloop'a kıyas seti.
