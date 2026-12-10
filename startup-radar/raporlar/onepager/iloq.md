# iLOQ – Startup One-Pager

**Skor: 86.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-12-10  |  🌟 Yeni Keşif

## Kimlik kartı

- **Web:** https://www.iloq.com
- **Ülke / kuruluş:** Finlandiya / 2003
- **Çalışan:** 300+  |  **Tip:** scale-up
- **Alan:** gomulu-edge – Pilsiz NFC/Kinetik Enerji Hasatlı Endüstriyel Akıllı Asma Kilit & Saha Erişim/LOTO Denetimi
- **TRL:** 9

## Ne yapıyor?

Finlandiya merkezli iLOQ, hiçbir pil veya kablo içermeyen; enerjisini teknisyenin telefonunun NFC alanından veya anahtarın itme hareketinden (kinetik hasat) alan ağır hizmet IP68 endüstriyel akıllı asma kilitleriyle kritik enerji tesislerinde yetkili saha kilitleme ve denetim izi sağlar.

## Tüpraş için kullanım alanı

- Trafo merkezleri, GES sahaları, uzak vana istasyonları ve tehlikeli ekipman dolaplarında pil değişimi gerektirmeyen dijital kilit ve kim-ne-zaman açtı denetim izi
- İş izni (Enablon) süreçleriyle entegre zaman kısıtlı müteahhit kilit yetkilendirmesi

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 4 | Binlerce saha kilidinde pil değiştirme kâbusunu ortadan kaldıran enerji hasatlı akıllı kilit mimarisi GES ve yardımcı tesisler için ideal. |
| Referans & kanıt | 20 | 4 | Avrupa'daki elektrik şalt, su ve gaz dağıtım tesislerinde yüz binlerce kilit sahada çalışıyor. |
| Saha uygunluğu (ATEX vb.) | 15 | 4 | Pilsiz IP68 paslanmaz çelik gövde aşırı sıcak/soğukta kusursuz; ancak Zone 1 içinde Ex-telefon zorunluluğu nedeniyle önce trafo/GES/Zone-dışı sahalarda denenmeli. |
| Mimari & veri güvenliği | 15 | 4 | AES-256 donanım şifreleme ve ISO 27001; bulut yönetim servisi yerine on-prem gereksinimi değerlendirilmeli. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; son derece olgun endüstriyel donanım. |
| Şirket sağlığı & vaat | 10 | 5 | Yüz milyonlarca Euro cirolu kârlı küresel ölçek şirketi (tedarikçi kulvarı; CVC yatırımı için uygun değil). |
| Ticari uygulanabilirlik | 10 | 5 | Batarya içermediği için Lityum-İyon tehlikeli madde gümrük engeline takılmaz; 10K EUR altında bile hızlı saha PoC yapılabilir. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Teyit edilmedi – Pilsiz yapıdadır ancak Zone 1 proses sahasında NFC akıllı telefon kullanımı yalnızca Ex-proof telefonlarla mümkündür; ATEX sertifika kapsamı teyit edilmelidir
- **IP / sıcaklık:** IP68 ağır dış ortam, -40°C ile +80°C (pil olmadığı için donma/akma yapmaz)
- **Haberleşme:** ISO 14443 NFC (akıllı telefon/anahtar üzerinden anlık yetki ve log aktarımı)
- **Deployment:** hibrit  |  **Veri lokasyonu:** ISO 27001 Avrupa bulutu + REST API entegrasyonu (on-prem sunucu opsiyonu sorgulanacak)
- **Entegrasyonlar:** REST API, iş izni / erişim kontrol yazılımları, Active Directory SSO

## Referanslar

- Avrupa Elektrik/Gaz İletim Şebekeleri & Kritik Altyapılar – satış – enerji-altyapı (kaynak: müşteri) https://www.iloq.com/en/industries/critical-infrastructure/
- iLOQ Kurumsal Ölçek & Yıllık Raporlama – satış – endüstriyel-güvenlik (kaynak: bağımsız) https://www.iloq.com/en/company/

## Finansman ve ticari

- **Toplam fon:** Kurumsal Özel Sermaye (Nordic Capital)  |  **Son tur:** Buyout / Scale-up
- **Yatırımcılar:** Nordic Capital
- **TR partner:** Avrupa/Orta Doğu distribütör ağı mevcut  |  **Fiyat bilgisi:** 20–30 adet H50S ağır hizmet akıllı asma kilit + yazılım PoC seti 10–15K EUR bütçeyle kolayca test edilebilir

## Kırmızı bayraklar

- 🟡 ATEX Zone 1 hidrokarbon ünitelerinde standart cep telefonuyla NFC okutulamaz; Ex-sertifikalı saha telefonlarıyla uyumu ve kilidin kendi ATEX sınıfı teyit edilmelidir.
- 🟡 Çoklu personel grup LOTO (çoklu kilit çoklayıcı kelepçe) iş akışına mekanik uyumu İSG ekibiyle doğrulanmalıdır.

## İlk görüşmede sorulacaklar

- iLOQ S50 endüstriyel asma kilitlerin resmi ATEX/IECEx sertifikası var mı ve i.safe MOBILE Ex-telefonların NFC anteniyle sorunsuz açılıyor mu?
- Enablon iş izni yazılımıyla REST API üzerinden otomatik kilit yetkisi tanımlama/iptal etme entegrasyon örneğiniz mevcut mu?

## Kaynaklar

- [T1] [iLOQ Battery-Free Smart Locking for Critical Infrastructure & Utilities](https://www.iloq.com/en/industries/critical-infrastructure/) 2026-12-10
- [T1] [iLOQ S50 NFC Energy-Harvesting Padlock Technical Datasheet](https://www.iloq.com/en/products/iloq-s50/) 2026-12-10
- [T2] [iloq.com Kurumsal Sicil](https://rdap.org/domain/iloq.com) 2026-12-10

## Notlar

Dijital LOTO / Akıllı Kilit ihtiyacında pil ve batarya-gümrük sorununu sıfırlayan donanım adayı.