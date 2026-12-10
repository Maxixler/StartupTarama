# Samotics – Startup One-Pager

**Skor: 95.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://samotics.com
- **Ülke / kuruluş:** Hollanda / 2015
- **Çalışan:** 100-150  |  **Tip:** scale-up
- **Alan:** endustriyel-ai – MCC Pano İçi Elektriksel İmza Analizi (ESA) ile ATEX Sensörsüz Kestirimci Bakım
- **TRL:** 9

## Ne yapıyor?

Hollanda merkezli ve ABB yatırımı olan Samotics (SAM4), ATEX proses sahasındaki ekipman üzerine hiçbir titreşim sensörü takmadan, güvenli elektrik odasındaki (MCC) motor kontrol kabininden yüksek frekanslı akım ve gerilim imzasını (ESA) analiz ederek pompa, kompresör ve fan arızalarını aylarca önceden yakalar.

## Tüpraş için kullanım alanı

- ATEX Zone 1, aşırı sıcak, korozyonlu veya dalgıç tip olduğu için klasik titreşim sensörü takılamayan kritik rafineri pompalarının güvenli MCC odasından 7/24 izlenmesi
- Pompa kavitasyonu, tıkanma, rulman/yatak hasarı ve yanı sıra motor enerji verimsizliğinin tek sensörle tespiti

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Rafineride erişimi zor, aşırı sıcak ve Zone 1 pompalarda kablo/ATEX maliyeti olmadan kestirimci bakım yapma avantajı eşsizdir. |
| Referans & kanıt | 20 | 5 | SABIC, ArcelorMittal, Nyrstar ve ABB ortaklığı ile ağır sanayide >%90 arıza yakalama başarısı kanıtlanmış. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | Montaj MCC elektrik panosu içinde klipsli akım sensörüyle 15-20 dakikada yapılır; sahada sıcak iş izni veya iskele gerekmez. |
| Mimari & veri güvenliği | 15 | 4 | ISO 27001 sertifikalı ve kontrol ağına yazma yapmayan pasif akım okuma mimarisi; bulut analitik zorunluluğuna karşı lokal işleme opsiyonu görüşülmeli. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; on binlerce endüstriyel AC motor ve pompada aktif. |
| Şirket sağlığı & vaat | 10 | 5 | Temmuz 2024'te ABB'nin %10 hisse alarak stratejik ortak olması finansal ve teknik riski minimize ediyor. |
| Ticari uygulanabilirlik | 10 | 4 | Birim kanal kurulumu hızlı, ATEX gümrük sertifikası derdi yok; yerli alternatif Artesis ile fiyat/performans kıyaslaması yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Sensörler patlayıcı sahaya değil, güvenli MCC elektrik panosu içindeki akım trafolarına (CT) klipsle takılır — ATEX bariyerini doğal olarak aşar!
- **IP / sıcaklık:** MCC kabin içi endüstriyel DIN-ray (-20°C ile +60°C)
- **Haberleşme:** Ethernet, 4G/LTE veya yerel OT ağ geçidi
- **Deployment:** hibrit  |  **Veri lokasyonu:** Avrupa ISO 27001 bulutu veya tek yönlü OT ağ geçidi + SAP PM entegrasyonu (on-prem opsiyonu teyit edilmeli)
- **Entegrasyonlar:** SAP PM, IBM Maximo, AVEVA PI System, REST API

## Referanslar

- SABIC & Nyrstar Ağır Proses Tesisleri – satış – petrokimya-metal (kaynak: müşteri) https://samotics.com/case-studies/
- Yorkshire Water & Anglian Water (Binlerce Dalgıç Pompa) – satış – endüstriyel-su (kaynak: müşteri) https://samotics.com/news/
- ABB Stratejik Yatırım & Küresel OEM Ortaklığı – partner – otomasyon (kaynak: bağımsız) https://new.abb.com/news/detail/116758/abb-announces-strategic-investment-and-partnership-with-samotics

## Finansman ve ticari

- **Toplam fon:** €35M+  |  **Son tur:** Series A Uzatma / Stratejik Yatırım (€20M+, Temmuz 2024, ABB & 83North)
- **Yatırımcılar:** ABB Technology Ventures, 83North
- **TR partner:** ABB Türkiye endüstriyel motor/sürücü servis ağı ile entegrasyon potansiyeli yüksek  |  **Fiyat bilgisi:** 10–15 kritik motor/pompalık 3 aylık PoC paketi 18–28K EUR bütçe bandına uygun

## Kırmızı bayraklar

- 🟡 SAM4 analitik motoru ağırlıklı olarak AB bulutu üzerinde çalışmaktadır; ham akım verisinin buluta çıkışı için BT/OT siber güvenlik onayı veya lokal edge işleme şartı teyit edilmelidir.
- 🟡 Yalnızca elektrik motoru tahrikli ekipmanlarda çalışır (buhar türbini tahrikli kompresörleri kapsamaz) ve Türkiye'de benzer MCSA/ESA alanında yerli Artesis ile karşılaştırılmalıdır.

## İlk görüşmede sorulacaklar

- Ham yüksek frekanslı akım/gerilim verisini tesis dışına çıkarmadan %100 on-prem analiz sunucu opsiyonunuz mevcut mu?
- Değişken hız sürücülü (VFD) orta gerilim rafineri pompalarında kavitasyon ve rulman iç bilezik hasarı tespit doğruluğunuz nedir?
- ABB Türkiye üzerinden yerel montaj ve 10 motorluk PoC paketi sunulabiliyor mu?

## Kaynaklar

- [T1] [Samotics SAM4 – Electrical Signature Analysis Asset Health & Energy](https://samotics.com/) 2026-12-10
- [T1] [ABB announces strategic investment and partnership with Samotics](https://new.abb.com/news/detail/116758/abb-announces-strategic-investment-and-partnership-with-samotics) 2026-12-10
- [T2] [Samotics Chemical & Petrochemical Case Studies (SABIC, Nyrstar)](https://samotics.com/case-studies/) 2026-12-10

## Notlar

ATEX sahaya sensör sokmadan MCC odasından pompa izleme için en güçlü aday.