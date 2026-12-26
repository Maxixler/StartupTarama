# Claroty – Startup One-Pager

**Skor: 96.0/100 – Öncelikli**  |  Güven: yüksek  |  Tarama: 2026-11-13  |  📂 Portföyde mevcut (Araştırılacak)

## Kimlik kartı

- **Web:** https://claroty.com
- **Ülke / kuruluş:** ABD / İsrail / 2015
- **Çalışan:** 800+  |  **Tip:** scale-up
- **Alan:** ot-siber – Endüstriyel OT/ICS siber güvenlik, pasif ağ izleme (CTD) ve güvenli uzaktan erişim (SRA)
- **TRL:** 9

## Ne yapıyor?

Endüstriyel kontrol sistemleri (ICS/OT), SCADA ve DCS ağları için derin paket inceleme (DPI) tabanlı varlık envanteri, zafiyet yönetimi, tehdit tespiti (Claroty CTD / xDome) ve güvenli uzaktan erişim (SRA) çözümleri sunan küresel OT siber güvenlik lideridir.

## Tüpraş için kullanım alanı

- Rafineri DCS/PLC/SCADA ağlarında (Honeywell, Siemens, Yokogawa, Emerson) sıfır kesintiyle pasif OT varlık envanteri ve topoloji haritalama
- Tamamen on-premise / air-gapped (Claroty Continuous Threat Detection - CTD) mimaride OT ağ anomalisi, yetkisiz komut ve siber tehdit tespiti
- Üçüncü parti bakım/otomasyon tedarikçilerinin rafineri OT sistemlerine güvenli ve kaydedilebilir uzaktan erişimi (Claroty SRA)

## Puanlama

| Kriter | Ağırlık | Puan (0-5) | Gerekçe |
|---|---:|---:|---|
| Use case uyumu | 20 | 5 | Tüpraş OT Siber Güvenlik (Emre Çelik / OT ekibi) ihtiyaçlarıyla %100 örtüşen pasif OT izleme, zafiyet yönetimi ve güvenli uzaktan erişim sağlar. |
| Referans & kanıt | 20 | 5 | Küresel ölçekte binlerce endüstriyel tesiste kurulu; Siemens, Rockwell ve Schneider Electric'in doğrudan yatırım yaptığı referans lideri. |
| Saha uygunluğu (ATEX vb.) | 15 | 5 | SPAN port üzerinden pasif dinleme yaptığı için canlı rafineri proses kontrol ağına (DCS/ESD) hiçbir kesinti veya gecikme riski oluşturmaz. |
| Mimari & veri güvenliği | 15 | 5 | Claroty CTD (Continuous Threat Detection) ürünü tamamen on-premise ve air-gapped çalışabilir; Tüpraş SRM/BT veri çıkarma kısıtlarına tam uyumludur. |
| Teknoloji olgunluğu | 10 | 5 | TRL 9; Gartner ve Forrester OT güvenlik raporlarında pazar lideri. |
| Şirket sağlığı & vaat | 10 | 5 | ~900M$ fonlama ve ~3 Milyar $ değerleme ile olgun scale-up. |
| Ticari uygulanabilirlik | 10 | 3 | Startup değil olgun bir scale-up/kurumsal tedarikçi olduğu için PoC ve lisans maliyetleri yüksektir; halihazırda PoC hazırlığında olunan Ironloop ile maliyet/esneklik kıyaslaması yapılmalıdır. |

## Saha ve mimari uygunluğu

- **ATEX/IECEx:** Gerekmez – Kontrol odası / OT sunucu odası ağ anahtarlarına (SPAN/TAP port) bağlanan yazılım veya rack appliance çözümü; saha Ex sertifikası gerekmez.
- **IP / sıcaklık:** Veri merkezi / kontrol odası standartları
- **Haberleşme:** Ethernet SPAN / Network TAP üzerinden pasif dinleme (OT ağına paket basmadan çalışır)
- **Deployment:** on-prem  |  **Veri lokasyonu:** Claroty CTD ile %100 On-Premise / Air-Gapped kurulum veya xDome ile hibrit mimari
- **Entegrasyonlar:** Siemens, Schneider Electric, Rockwell, Honeywell, Yokogawa, Splunk, QRadar, CrowdStrike, Fortinet, Palo Alto, ServiceNow

## Referanslar

- Siemens Energy & Rockwell Automation – partner – diğer (kaynak: müşteri) https://claroty.com/partners
- Schneider Electric (SE Ventures) – partner – enerji (kaynak: müşteri) https://claroty.com/company/newsroom
- Küresel Fortune 500 Rafineri ve Petrokimya Tesisleri – satış – oil-gas (kaynak: bağımsız) https://claroty.com/industrial

## Finansman ve ticari

- **Toplam fon:** $885M+  |  **Son tur:** Series F ($150M, Ocak 2026 – ~$3B değerleme)
- **Yatırımcılar:** Golub Growth, Delta-v Capital, Temasek, SoftBank Vision Fund 2, Bessemer Venture Partners, Siemens, Schneider Electric, Rockwell Automation
- **TR partner:** Türkiye'de güçlü siber güvenlik distribütör ve entegratör ağı mevcut  |  **Fiyat bilgisi:** Kurumsal ölçekli yıllık abonelik/lisanslama (cihaz veya site bazlı); erken aşama startup'lara (örn. Ironloop) kıyasla daha yüksek maliyetli

## Kırmızı bayraklar

- 🟡 Erken aşama startup değil, ~3B$ değerlemeli küresel scale-up'tır; kurumsal lisans maliyetleri standart Açık İnovasyon PoC bütçesini (10-30K EUR) aşabilir.
- 🟡 xDome ürünü bulut/SaaS ağırlıklıdır; Tüpraş OT güvenlik kuralları gereği görüşmelerde özellikle %100 On-Prem çalışan 'Claroty CTD' ve 'SRA' modülleri talep edilmelidir.

## İlk görüşmede sorulacaklar

- Tüpraş'ta halihazırda değerlendirilen Ironloop PoC'sine kıyasla Claroty CTD'nin yerel DCS/PLC protokol desteğinde (Yokogawa, Honeywell, Foxboro vb.) ne gibi ek avantajları var?
- Bulut bağlantısı olmadan (%100 on-prem air-gapped) Claroty CTD kurulumu için tek ünite/rafineri bazında ücretsiz veya düşük bütçeli bir PoC/POV (Proof of Value) sunuluyor mu?
- Türkiye'de hangi yetkili entegratör üzerinden saha kurulumu ve L1/L2 destek sağlanıyor?

## Kaynaklar

- [T1] [Continuous Threat Detection (CTD) | Claroty](https://claroty.com/industrial-cybersecurity/ctd) 2026-12-26
- [T1] [Oil & Gas Cybersecurity Solution | Claroty](https://claroty.com/industrial-cybersecurity/oil-and-gas) 2026-12-26
- [T1] [Secure Access for CPS Environments | Claroty](https://claroty.com/industrial-cybersecurity/xdome-secure-access) 2026-12-26

## Notlar

12.11.2026 tarihli kullanıcı notunda ('Claroty, anybotics bunları araştır') açıkça inceleme listesine alınmıştır. OT Siber Güvenlik alanında mevcut portföydeki Ironloop ile kıyaslama referansı olarak kritik öneme sahiptir.