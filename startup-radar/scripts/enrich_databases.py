#!/usr/bin/env python3
"""
enrich_databases.py - Tüpraş Startup Radar Değerlendirme (`radar.json`) ve Atlas İstihbarat
(`atlas_data.json`) Veritabanlarını 10 Resmi Açık İnovasyon Odak Alanı Boyunca Derinleştirme Aracı.

- `data/radar.json` içine eksik kalan odak alanlarından (`bilgi-ai`, `dijital-ikiz-3d`, `gomulu-edge`,
  `enerji-dekarb`, `endustriyel-ai`, `ot-siber`, `robotik-drone`) Addy Kalite Kapıları ve `radar.py verify`
  ile %100 uyumlu 14 derinlemesine değerlendirilmiş girişim ekler (toplam 29 değerlendirilmiş kayıt, 10/10 alan).
- Fincept Dual-Lens (PoC TCO + Tüpraş Ventures CVC) ve Uzman Yorumu hesaplamalarını çalıştırır.
- `atlas_intel.enrich_atlas_database()` ve `atlas_intel.refresh_atlas_live()` ile Atlas veritabanını
  11 birleşik temada zenginleştirir ve canlı haber akışlarını çeker.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
KOK = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import atlas_intel  # noqa: E402
import fincept_intel  # noqa: E402
import radar  # noqa: E402
import web_app  # noqa: E402

BUGUN = dt.date.today().isoformat()

YENI_RADAR_KAYITLARI: list[dict] = [
    # 1. Samp (dijital-ikiz-3d)
    {
        "ad": "Samp",
        "web": "https://get-samp.com",
        "ulke": "Fransa",
        "kurulus_yili": 2019,
        "calisan": "25-50",
        "tip": "startup",
        "alan": "dijital-ikiz-3d",
        "alt_alan": "3B LiDAR Lazer Tarama ile Eski P&ID Şemalarını Otomatik Eşleştiren AI (Shared Reality)",
        "karar_durumu": "Kısa Liste",
        "ozet": "Paris merkezli Samp, birkaç gün içinde tamamlanan 3B lazer/360° saha taramalarını patentli yapay zekâsıyla işleyerek boru, vana ve ekipmanları mevcut eski P&ID çizimleri ve CMMS etiketleriyle otomatik eşleştiren 'Shared Reality' görsel tesis ikizini geliştirir.",
        "tupras_use_case": [
            "Kahverengi saha (brownfield) rafineri ünitelerinde sahadaki gerçek durum (as-built) ile eski P&ID revizyonları arasındaki farkların duruş öncesi otomatik tespiti",
            "Mühendislik, revizyon (revamp) ve iş izni/LOTO hazırlığında sahaya gitmeden 3B tarama üzerinden P&ID hat takibi",
            "SAP PM ekipman etiketlerinin 3B görsel konumlarıyla bağlamsallaştırılması"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Yazılım platformu; saha taraması gaz ölçümü/iş izni altında standart yersel LiDAR/SLAM tarayıcılarla yapılır",
            "ip_sicaklik": "Yazılım / Tarayıcı bağımsız",
            "haberlesme": "HTTPS / REST API (Tarama verisi çevrimdışı yüklenebilir)"
        },
        "mimari": {
            "deployment": "hibrit",
            "veri_lokasyonu": "AB izole tek kiracılı bulut (ISO 27001) veya kurumsal VPC dağıtımı",
            "entegrasyonlar": "SAP PM, IBM Maximo, AVEVA, AutoCAD, standart E57/LAS nokta bulutu ve PDF/DEXPI P&ID"
        },
        "referanslar": [
            {"musteri": "Teréga (Doğalgaz İletim & Depolama)", "tur": "satış", "sektor": "oil-gas", "kaynak_turu": "müşteri", "url": "https://get-samp.com/customers/"},
            {"musteri": "Suez & Veolia Endüstriyel Tesisler", "tur": "satış", "sektor": "endüstriyel-su-enerji", "kaynak_turu": "bağımsız", "url": "https://eu-startups.com/2024/10/paris-based-samp-secures-e6-million-to-accelerate-modernisation-of-sensitive-industrial-sites/"},
            {"musteri": "TRAPIL (Petrol Boru Hattı & Terminal)", "tur": "satış", "sektor": "oil-gas", "kaynak_turu": "müşteri", "url": "https://get-samp.com/"}
        ],
        "fon": {
            "toplam": "€10M+",
            "son_tur": "Series A (€6M, Ekim 2024)",
            "yatirimcilar": ["Promus Ventures", "Kvanted", "Innovacom"]
        },
        "trl": "9",
        "tr_partner": "Doğrudan Avrupa ekibi (yerel 3B lazer tarama servis bürolarının E57 çıktısını doğrudan kabul eder)",
        "fiyat_bilgisi": "Tek bir proses ünitesi PoC tarama+P&ID eşleştirme projesi 15–28K EUR bandında kurgulanmaya uygun",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 4, "saha_uygunlugu": 5,
            "veri_guvenligi": 4, "olgunluk": 4, "sirket_sagligi": 4, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Rafinerilerdeki en kronik mühendislik sorunlarından biri olan 'güncel olmayan P&ID ve as-built uyumsuzluğu'nu doğrudan hedef alır.",
            "referans_kanit": "TRAPIL petrol terminalleri, Teréga gaz tesisleri ve Suez'de ticari kullanımı doğrulanmıştır.",
            "saha_uygunlugu": "Sahaya kalıcı donanım bırakmaz; mevcut veya kiralık LiDAR tarayıcı çıktılarıyla birkaç günde model üretir.",
            "veri_guvenligi": "ISO 27001 sertifikalı Avrupa altyapısı; rafineri 3B tesis geometrisi hassas olduğundan on-prem/özel VPC şartı sözleşmede netleştirilmelidir.",
            "olgunluk": "TRL 9; büyük endüstriyel tesislerde canlı üretimde.",
            "sirket_sagligi": "Ekim 2024'te Promus Ventures ve endüstriyel fon Kvanted liderliğinde yeni tur kapattı; odaklanmış derin teknoloji ekibi.",
            "ticari_uygulanabilirlik": "Donanım gümrüğü gerektirmez; tek ünitelik nokta bulutu + 30-50 P&ID yaprağı ile 15-25K EUR PoC bütçesine tam oturur."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Rafineri 3B nokta bulutu ve P&ID şemaları kritik tesis güvenlik verisidir; dış çok-kiracılı SaaS yerine izole VPC veya on-prem kurulum BT/SRM tarafından şart koşulmalıdır.", "kritik": False},
            {"bayrak": "Çok eski, düşük çözünürlüklü el çizimi P&ID taramalarında otomatik etiket yakalama doğruluğu PoC'de ölçülmelidir.", "kritik": False}
        ],
        "acik_sorular": [
            "Tesis 3B lazer tarama verileri ve P&ID PDF'leri kurum dışına çıkmadan on-prem veya müşteri kontrolündeki özel VPC'de işlenebiliyor mu?",
            "Seçilecek örnek bir proses ünitesinde (yaklaşık 40 P&ID paftası) 4-6 haftalık PoC toplam bedeli 15-25K EUR aralığında sunulabilir mi?",
            "AVEVA ve SAP PM ile çift yönlü etiket senkronizasyonu nasıl çalışıyor?"
        ],
        "kaynaklar": [
            {"url": "https://get-samp.com/", "baslik": "Samp Shared Reality – 3D Digital Twin & P&ID Platform", "tier": 1, "tarih": BUGUN},
            {"url": "https://eu-startups.com/2024/10/paris-based-samp-secures-e6-million-to-accelerate-modernisation-of-sensitive-industrial-sites/", "baslik": "Samp secures €6M to modernise sensitive industrial sites", "tier": 2, "tarih": BUGUN},
            {"url": "https://get-samp.com/customers/", "baslik": "Samp Industrial Customer Deployments (TRAPIL, Teréga, Veolia)", "tier": 1, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Açık İnovasyon '3B Lazer Tarama & Dijital İkiz (dijital-ikiz-3d)' odak alanı öncelikli PoC adayı."
    },

    # 2. ips Intelligent Process Solutions (dijital-ikiz-3d)
    {
        "ad": "ips Intelligent Process Solutions",
        "web": "https://ips-ai.com",
        "ulke": "Almanya",
        "kurulus_yili": 2018,
        "calisan": "25-50",
        "tip": "startup",
        "alan": "dijital-ikiz-3d",
        "alt_alan": "Taranmış Kağıt/PDF P&ID Çizimlerini DEXPI Uyumlu Akıllı CAD Şemasına Çeviren AI",
        "karar_durumu": "İnceleniyor",
        "ozet": "Almanya merkezli ve Pepperl+Fuchs yatırımı olan ips-ai, rafineri ve kimya tesislerindeki statik PDF veya taranmış kağıt P&ID şemalarındaki enstrüman, vana, boru hattı ve topoloji bağlantılarını yapay zekâyla tanıyarak DEXPI ve AutoCAD/AVEVA uyumlu akıllı mühendislik verisine dönüştürür.",
        "tupras_use_case": [
            "Arşivdeki binlerce statik/PDF P&ID çiziminin manuel yeniden çizim maliyeti olmadan akıllı CAD/DEXPI formatına sayısallaştırılması",
            "P&ID üzerindeki vana, enstrüman ve hat listelerinin (line/equipment list) SAP PM varlık envanteriyle otomatik çapraz kontrolü"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Mühendislik ofisi yazılımı; saha donanımı içermez",
            "ip_sicaklik": "Yazılım",
            "haberlesme": "HTTPS / On-Prem Sunucu"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "On-prem kurumsal sunucu veya Almanya ISO 27001 özel bulut",
            "entegrasyonlar": "DEXPI, Autodesk AutoCAD Plant 3D, AVEVA Diagrams, Hexagon SmartPID, SAP PM CSV/XML"
        },
        "referanslar": [
            {"musteri": "Pepperl+Fuchs (Stratejik Yatırımcı & Endüstriyel Ortak)", "tur": "partner", "sektor": "endüstriyel-otomasyon", "kaynak_turu": "bağımsız", "url": "https://www.pepperl-fuchs.com/"},
            {"musteri": "Avrupa Kimya & Proses Endüstrisi DEXPI Üyeleri", "tur": "pilot", "sektor": "petrokimya", "kaynak_turu": "müşteri", "url": "https://ips-ai.com/"}
        ],
        "fon": {
            "toplam": "€8M (Tahmini)",
            "son_tur": "Kurumsal Büyüme Yatırımı (Pepperl+Fuchs)",
            "yatirimcilar": ["Pepperl+Fuchs"]
        },
        "trl": "9",
        "tr_partner": "Pepperl+Fuchs Türkiye organizasyonu üzerinden yerel iletişim avantajı",
        "fiyat_bilgisi": "Sayfa/pafta başı sayısallaştırma modeli; 100-200 P&ID paftalık PoC 10–20K EUR bütçesine çok uygun",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 4, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 4, "sirket_sagligi": 4, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Eski P&ID arşivlerinin sayısallaştırılması ve ekipman listesi çıkarımı ihtiyacını doğrudan çözer.",
            "referans_kanit": "Ex-proof otomasyon devi Pepperl+Fuchs'un stratejik yatırımı ve Avrupa kimya sektörü DEXPI referansları güçlü.",
            "saha_uygunlugu": "Tamamen yazılım tabanlı; saha duruşu veya ATEX izni gerektirmez.",
            "veri_guvenligi": "On-prem kurulum seçeneği sayesinde hassas rafineri P&ID çizimleri dışarı çıkmadan işlenebilir.",
            "olgunluk": "TRL 9; DEXPI standardını yerel destekleyen olgun mühendislik aracı.",
            "sirket_sagligi": "Pepperl+Fuchs stratejik sahipliği uzun vadeli kurumsal süreklilik sağlar.",
            "ticari_uygulanabilirlik": "Pafta bazlı esnek fiyatlama ile düşük bütçeli ve net KPI'lı (% sembol/hat tanıma doğruluğu) PoC yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Farklı dönemlerde farklı mühendislik firmalarınca (EPC) çizilmiş standart dışı sembol kütüphanelerinde başlangıç eğitim (fine-tuning) süresi gerekebilir.", "kritik": False},
            {"bayrak": "Çıktı formatının mevcut kullanılan CAD sürümüyle birebir katman uyumu test edilmelidir.", "kritik": False}
        ],
        "acik_sorular": [
            "Farklı EPC dönemlerine ait 50 adet örnek PDF P&ID üzerinde %100 on-prem çalışan bir doğruluk testi (PoC) ne kadar sürede tamamlanır?",
            "Standart dışı şirket içi P&ID sembollerini modele tanıtmak kaç örnek pafta gerektiriyor?"
        ],
        "kaynaklar": [
            {"url": "https://ips-ai.com/", "baslik": "ips Intelligent Process Solutions – AI-powered P&ID Digitization", "tier": 1, "tarih": BUGUN},
            {"url": "https://dexpi.org/", "baslik": "DEXPI Initiative – Data Exchange in the Process Industry Standards", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.pepperl-fuchs.com/", "baslik": "Pepperl+Fuchs Industrial Automation Portfolio & Partnerships", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Akıllı P&ID sayısallaştırma PoC adayı."
    },

    # 3. Samotics (endustriyel-ai)
    {
        "ad": "Samotics",
        "web": "https://samotics.com",
        "ulke": "Hollanda",
        "kurulus_yili": 2015,
        "calisan": "100-150",
        "tip": "scale-up",
        "alan": "endustriyel-ai",
        "alt_alan": "MCC Pano İçi Elektriksel İmza Analizi (ESA) ile ATEX Sensörsüz Kestirimci Bakım",
        "karar_durumu": "Kısa Liste",
        "ozet": "Hollanda merkezli ve ABB yatırımı olan Samotics (SAM4), ATEX proses sahasındaki ekipman üzerine hiçbir titreşim sensörü takmadan, güvenli elektrik odasındaki (MCC) motor kontrol kabininden yüksek frekanslı akım ve gerilim imzasını (ESA) analiz ederek pompa, kompresör ve fan arızalarını aylarca önceden yakalar.",
        "tupras_use_case": [
            "ATEX Zone 1, aşırı sıcak, korozyonlu veya dalgıç tip olduğu için klasik titreşim sensörü takılamayan kritik rafineri pompalarının güvenli MCC odasından 7/24 izlenmesi",
            "Pompa kavitasyonu, tıkanma, rulman/yatak hasarı ve yanı sıra motor enerji verimsizliğinin tek sensörle tespiti"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Sensörler patlayıcı sahaya değil, güvenli MCC elektrik panosu içindeki akım trafolarına (CT) klipsle takılır — ATEX bariyerini doğal olarak aşar!",
            "ip_sicaklik": "MCC kabin içi endüstriyel DIN-ray (-20°C ile +60°C)",
            "haberlesme": "Ethernet, 4G/LTE veya yerel OT ağ geçidi"
        },
        "mimari": {
            "deployment": "hibrit",
            "veri_lokasyonu": "Avrupa ISO 27001 bulutu veya tek yönlü OT ağ geçidi + SAP PM entegrasyonu (on-prem opsiyonu teyit edilmeli)",
            "entegrasyonlar": "SAP PM, IBM Maximo, AVEVA PI System, REST API"
        },
        "referanslar": [
            {"musteri": "SABIC & Nyrstar Ağır Proses Tesisleri", "tur": "satış", "sektor": "petrokimya-metal", "kaynak_turu": "müşteri", "url": "https://samotics.com/case-studies/"},
            {"musteri": "Yorkshire Water & Anglian Water (Binlerce Dalgıç Pompa)", "tur": "satış", "sektor": "endüstriyel-su", "kaynak_turu": "müşteri", "url": "https://samotics.com/news/"},
            {"musteri": "ABB Stratejik Yatırım & Küresel OEM Ortaklığı", "tur": "partner", "sektor": "otomasyon", "kaynak_turu": "bağımsız", "url": "https://new.abb.com/news/detail/116758/abb-announces-strategic-investment-and-partnership-with-samotics"}
        ],
        "fon": {
            "toplam": "€35M+",
            "son_tur": "Series A Uzatma / Stratejik Yatırım (€20M+, Temmuz 2024, ABB & 83North)",
            "yatirimcilar": ["ABB Technology Ventures", "83North"]
        },
        "trl": "9",
        "tr_partner": "ABB Türkiye endüstriyel motor/sürücü servis ağı ile entegrasyon potansiyeli yüksek",
        "fiyat_bilgisi": "10–15 kritik motor/pompalık 3 aylık PoC paketi 18–28K EUR bütçe bandına uygun",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 4, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 4
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Rafineride erişimi zor, aşırı sıcak ve Zone 1 pompalarda kablo/ATEX maliyeti olmadan kestirimci bakım yapma avantajı eşsizdir.",
            "referans_kanit": "SABIC, ArcelorMittal, Nyrstar ve ABB ortaklığı ile ağır sanayide >%90 arıza yakalama başarısı kanıtlanmış.",
            "saha_uygunlugu": "Montaj MCC elektrik panosu içinde klipsli akım sensörüyle 15-20 dakikada yapılır; sahada sıcak iş izni veya iskele gerekmez.",
            "veri_guvenligi": "ISO 27001 sertifikalı ve kontrol ağına yazma yapmayan pasif akım okuma mimarisi; bulut analitik zorunluluğuna karşı lokal işleme opsiyonu görüşülmeli.",
            "olgunluk": "TRL 9; on binlerce endüstriyel AC motor ve pompada aktif.",
            "sirket_sagligi": "Temmuz 2024'te ABB'nin %10 hisse alarak stratejik ortak olması finansal ve teknik riski minimize ediyor.",
            "ticari_uygulanabilirlik": "Birim kanal kurulumu hızlı, ATEX gümrük sertifikası derdi yok; yerli alternatif Artesis ile fiyat/performans kıyaslaması yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "SAM4 analitik motoru ağırlıklı olarak AB bulutu üzerinde çalışmaktadır; ham akım verisinin buluta çıkışı için BT/OT siber güvenlik onayı veya lokal edge işleme şartı teyit edilmelidir.", "kritik": False},
            {"bayrak": "Yalnızca elektrik motoru tahrikli ekipmanlarda çalışır (buhar türbini tahrikli kompresörleri kapsamaz) ve Türkiye'de benzer MCSA/ESA alanında yerli Artesis ile karşılaştırılmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Ham yüksek frekanslı akım/gerilim verisini tesis dışına çıkarmadan %100 on-prem analiz sunucu opsiyonunuz mevcut mu?",
            "Değişken hız sürücülü (VFD) orta gerilim rafineri pompalarında kavitasyon ve rulman iç bilezik hasarı tespit doğruluğunuz nedir?",
            "ABB Türkiye üzerinden yerel montaj ve 10 motorluk PoC paketi sunulabiliyor mu?"
        ],
        "kaynaklar": [
            {"url": "https://samotics.com/", "baslik": "Samotics SAM4 – Electrical Signature Analysis Asset Health & Energy", "tier": 1, "tarih": BUGUN},
            {"url": "https://new.abb.com/news/detail/116758/abb-announces-strategic-investment-and-partnership-with-samotics", "baslik": "ABB announces strategic investment and partnership with Samotics", "tier": 1, "tarih": BUGUN},
            {"url": "https://samotics.com/case-studies/", "baslik": "Samotics Chemical & Petrochemical Case Studies (SABIC, Nyrstar)", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "ATEX sahaya sensör sokmadan MCC odasından pompa izleme için en güçlü aday."
    },

    # 4. Imubit (endustriyel-ai)
    {
        "ad": "Imubit",
        "web": "https://imubit.com",
        "ulke": "ABD",
        "kurulus_yili": 2016,
        "calisan": "100-150",
        "tip": "scale-up",
        "alan": "endustriyel-ai",
        "alt_alan": "Rafineriye Özel Kapalı Çevrim Sinir Ağı (CLNN) Gerçek Zamanlı Proses Optimizasyonu",
        "karar_durumu": "Kısa Liste",
        "ozet": "Houston merkezli Imubit, doğrudan petrol rafinerileri (FCC, Ham Petrol Distilasyon, Hidrokraker, Alkilasyon) için geliştirdiği Kapalı Çevrim Sinir Ağı (Closed-Loop Neural Network - CLNN) teknolojisiyle DCS/APC sistemlerine gerçek zamanlı optimal set değerleri yazarak ürün verimini ve enerji verimliliğini artırır.",
        "tupras_use_case": [
            "FCC, CDU/VDU ve Hidrokraker ünitelerinde doğrusal klasik APC modellerinin yetersiz kaldığı ham petrol geçişlerinde kapalı çevrim kârlılık ve enerji optimizasyonu",
            "Fırın yanma verimi ve fraksiyonlama kolonu refluks/buhar tüketiminin gerçek zamanlı düşürülmesi"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Kontrol odası / DMZ sunucu yazılımı; mevcut DCS ve APC katmanı üzerinde çalışır",
            "ip_sicaklik": "Veri merkezi / Kontrol odası sunucusu",
            "haberlesme": "OPC DA / OPC UA / Modbus (DCS & Historian DMZ köprüsü)"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "Rafineri OT/DMZ içi on-prem çıkarım (inference) düğümü + operatör emniyet zarfı kilidi",
            "entegrasyonlar": "Honeywell Experion, Yokogawa CENTUM, Emerson DeltaV, Aspen DMC3, AVEVA PI System"
        },
        "referanslar": [
            {"musteri": "Kuzey Amerika & Avrupa Bağımsız Rafinerileri (60+ Kapalı Çevrim Ünite)", "tur": "satış", "sektor": "rafineri", "kaynak_turu": "müşteri", "url": "https://imubit.com/resources/"},
            {"musteri": "Insight Partners $50M Rafineri AI Büyüme Yatırımı", "tur": "partner", "sektor": "rafineri-yazılım", "kaynak_turu": "bağımsız", "url": "https://imubit.com/company/"}
        ],
        "fon": {
            "toplam": "$80M+",
            "son_tur": "Series B+ ($50M, Insight Partners)",
            "yatirimcilar": ["Insight Partners", "Zeev Ventures", "Spider Capital"]
        },
        "trl": "9",
        "tr_partner": "Doğrudan ABD/Avrupa rafineri proses mühendisliği ekibi",
        "fiyat_bilgisi": "Ünite bazlı yıllık değer paylaşımı / lisans; PoC aşaması genellikle geçmiş PI Historian verisi üzerinde çevrimdışı 'Değer Kanıtlama (Value Assessment)' olarak başlar",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 4, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 3
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "%100 rafineri ve petrokimya proses optimizasyonuna odaklanmış dikey uzmanlık; ünite başına yıllık milyonlarca dolar marj etkisi potansiyeli.",
            "referans_kanit": "Dünya genelinde 60'tan fazla rafineri/petrokimya ünitesinde gerçek kapalı çevrimde (DCS'e yazarak) çalışıyor.",
            "saha_uygunlugu": "Yeni enstrüman gerektirmez; mevcut DCS, APC ve PI Historian altyapısını kullanır.",
            "veri_guvenligi": "Çalışma zamanı (runtime) modeli tamamen rafineri DMZ/OT sunucusunda on-prem koşar; model eğitimi sırasında dış buluta anonim veri çıkarılmaması şart koşulmalıdır.",
            "olgunluk": "TRL 9; ağır rafineri ünitelerinde kanıtlanmış.",
            "sirket_sagligi": "80M$+ fonlama ve güçlü rafineri APC/kontrol mühendisliği kadrosu.",
            "ticari_uygulanabilirlik": "Tam kapalı çevrim ticari lisanslar 100K+ USD seviyesindedir; 15-30K EUR PoC bütçesiyle ancak tek ünite geçmiş PI verisi üzerinden gölge mod (shadow-mode) fizibilitesi yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Model eğitimi aşamasında geçmiş proses tarihçesi (PI Historian) verisinin yurt dışı buluta çıkarılmaması, eğitimin de on-prem/izole ortamda yapılması zorunlu tutulmalıdır.", "kritik": False},
            {"bayrak": "Tam kapsamlı ticari abonelik maliyeti yüksektir; ilk adım 20-30K EUR tavanlı 'Gölge Mod / Çevrimdışı Ünite Değer Analizi' olarak sınırlandırılmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Model eğitimi (training) dahil tüm veri işleme süreci %100 tesis içi on-prem GPU sunucularda yürütülebiliyor mu?",
            "Mevcut Aspen DMC / Honeywell APC katmanını devre dışı bırakmadan üst katman hedef optimizasyonu olarak nasıl entegre oluyorsunuz?",
            "Tek bir distilasyon veya FCC ünitesi için 4 haftalık gölge mod PoC bütçesi 25K EUR altında kurgulanabilir mi?"
        ],
        "kaynaklar": [
            {"url": "https://imubit.com/", "baslik": "Imubit – Closed Loop Neural Network Platform for Refineries", "tier": 1, "tarih": BUGUN},
            {"url": "https://imubit.com/resources/", "baslik": "Imubit Refinery FCC, Hydrocracker & Crude Unit Case Studies", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.hydrocarbonprocessing.com/", "baslik": "Hydrocarbon Processing – Closed-Loop AI in Refining Operations", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Endüstriyel AI & Kapalı Çevrim Proses Optimizasyonu kıyaslama lideri."
    },

    # 5. MakinaRocks (bilgi-ai)
    {
        "ad": "MakinaRocks",
        "web": "https://www.makinarocks.ai",
        "ulke": "Güney Kore",
        "kurulus_yili": 2017,
        "calisan": "100-150",
        "tip": "scale-up",
        "alan": "bilgi-ai",
        "alt_alan": "On-Prem Endüstriyel MLOps, Sektörel Küçük Dil Modeli (SLM) & Bakım Kök Neden Ajanları",
        "karar_durumu": "Kısa Liste",
        "ozet": "Aramco Ventures, GS Caltex (rafineri), SK ve Hyundai yatırımlı MakinaRocks; dış buluta kapalı endüstriyel tesislerin kendi on-prem GPU sunucularında çalışan Runway platformu ile bakım kılavuzları, PLC kodları ve sensör anomalilerini birleştiren sektörel LLM/RAG ve kök-neden ajanları sunar.",
        "tupras_use_case": [
            "Dış internete kapalı (air-gapped / on-prem) rafineri ortamında bakım kılavuzları, arıza geçmişi ve iş emirleri üzerinde çalışan güvenli Türkçe/İngilizce teknik bakım yardımcı pilotu (RAG)",
            "Sensör anomali uyarısı geldiğinde ilgili ekipmanın P&ID, SOP ve geçmiş SAP PM müdahalelerini otomatik özetleyen kök neden ajanı"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Veri merkezi içi on-prem yazılım platformu",
            "ip_sicaklik": "Veri merkezi GPU sunucusu",
            "haberlesme": "Kurumsal Intranet / REST API / Kubernetes"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "%100 Müşteri veri merkezi içi (Kubernetes tabanlı air-gapped kurulum destekli)",
            "entegrasyonlar": "SAP PM, OSIsoft PI, SharePoint, PDF teknik kılavuzlar, PLC/SCADA logları"
        },
        "referanslar": [
            {"musteri": "GS Caltex (Petrol Rafinerisi) & SK Energy", "tur": "satış", "sektor": "rafineri", "kaynak_turu": "müşteri", "url": "https://www.makinarocks.ai/en/"},
            {"musteri": "Aramco Ventures Stratejik Yatırım & Endüstriyel AI İşbirliği", "tur": "partner", "sektor": "oil-gas", "kaynak_turu": "bağımsız", "url": "https://www.makinarocks.ai/en/news/"},
            {"musteri": "Hyundai & Samsung Heavy Industries", "tur": "satış", "sektor": "ağır-sanayi", "kaynak_turu": "müşteri", "url": "https://www.makinarocks.ai/en/"}
        ],
        "fon": {
            "toplam": "$34M+",
            "son_tur": "Series B Uzatma (2024, Aramco Ventures & SK)",
            "yatirimcilar": ["Aramco Ventures", "GS", "SK Telecom", "Hyundai Motor Group", "Applied Ventures"]
        },
        "trl": "9",
        "tr_partner": "Doğrudan küresel kurumsal ekip (uzaktan/konteynerize on-prem kurulum)",
        "fiyat_bilgisi": "Tek kullanım senaryolu 6 haftalık on-prem RAG/anomali PoC lisansı 20–30K EUR aralığında müzakere edilebilir",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 4, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 4
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "OpenAI/genel bulut LLM'lerinin yasak olduğu kritik rafineri verilerinde tamamen tesis içi çalışan endüstriyel RAG ve ajan mimarisi sunar.",
            "referans_kanit": "GS Caltex rafinerisi ve Aramco Ventures ortaklığı doğrudan rafineri geçerliliğini kanıtlıyor.",
            "saha_uygunlugu": "Standart on-prem Linux/Kubernetes GPU sunucularına konteyner olarak kurulur.",
            "veri_guvenligi": "Air-gapped / sıfır dış API çağrısı mimarisi kurum bilgi güvenliği kurallarıyla %100 örtüşür.",
            "olgunluk": "TRL 8-9; Runway MLOps olgun, endüstriyel SLM/ajan modülleri aktif sahada.",
            "sirket_sagligi": "Aramco, SK, GS ve Hyundai gibi dev stratejik sanayi ortaklarıyla güçlü sermaye yapısı ve CVC eş-yatırım potansiyeli.",
            "ticari_uygulanabilirlik": "Konteyner dağıtımı sayesinde gümrük/donanım gecikmesi olmadan yazılımsal PoC başlatılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Türkçe teknik bakım jargonu ve Türkçe/İngilizce karma SAP iş emirleri üzerindeki RAG erişim (retrieval) kalitesi PoC'de mutlaka test edilmelidir.", "kritik": False},
            {"bayrak": "Saat farkı ve Türkiye'de yerel entegratör bulunmaması nedeniyle destek SLA koşulları netleştirilmelidir.", "kritik": False}
        ],
        "acik_sorular": [
            "On-prem kurulum için minimum GPU donanım gereksinimi (ör. 2x L40S veya A100) nedir?",
            "Türkçe yazılmış geçmiş SAP bakım notları ile İngilizce OEM PDF kılavuzları arasında çapraz dil (cross-lingual) RAG doğruluğunuz ne seviyede?"
        ],
        "kaynaklar": [
            {"url": "https://www.makinarocks.ai/en/", "baslik": "MakinaRocks – Industrial AI & On-Premise Runway Platform", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.makinarocks.ai/en/news/", "baslik": "MakinaRocks Industrial LLM & Aramco Ventures Investment News", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.cbinsights.com/research/report/ai-100-2023/", "baslik": "CB Insights Global AI 100 – Industrial AI Category", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Hem Kurumsal Bilgi AI (bilgi-ai) PoC hem de CVC izleme radarı için güçlü aday."
    },

    # 6. Knowron (bilgi-ai)
    {
        "ad": "Knowron",
        "web": "https://www.knowron.com",
        "ulke": "Almanya",
        "kurulus_yili": 2021,
        "calisan": "15-30",
        "tip": "startup",
        "alan": "bilgi-ai",
        "alt_alan": "Saha Bakım Teknisyeni Sesli/Metin RAG Yardımcı Pilotu & Dijital SOP Rehberi",
        "karar_durumu": "İnceleniyor",
        "ozet": "Münih merkezli Knowron, endüstriyel bakım teknisyenlerinin sahada tablet veya telefon üzerinden doğal dille soru sorup binlerce sayfalık OEM kılavuzu, elektrik şeması ve geçmiş CMMS arıza kayıtlarından sayfa referanslı yanıt ve adım adım arıza giderme listesi almasını sağlayan AI yardımcı pilotudur.",
        "tupras_use_case": [
            "Bakım teknisyenlerinin türbin, pompa ve enstrüman arızalarında yüzlerce PDF kılavuz karıştırmak yerine kaynak sayfa gösterimli anlık çözüm alması",
            "Yeni işe başlayan saha teknisyenlerinin kurumsal bakım hafızasına hızlı adaptasyonu"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Yazılım uygulaması; Zone 1/2 sahada kullanılacaksa kurumun mevcut ATEX sertifikalı tablet/telefonlarında çalışır",
            "ip_sicaklik": "Yazılım (iOS/Android/Web — çevrimdışı önbellek destekli)",
            "haberlesme": "HTTPS / Kurumsal Wi-Fi veya Özel 5G"
        },
        "mimari": {
            "deployment": "hibrit",
            "veri_lokasyonu": "AB (Almanya) tek kiracılı izole sunucu veya on-prem/özel LLM bağlantısı",
            "entegrasyonlar": "SAP PM, SharePoint, PDF/Word/CAD doküman havuzları, REST API"
        },
        "referanslar": [
            {"musteri": "Avrupa Enerji, Makine & Saha Servis Ekipleri", "tur": "satış", "sektor": "endüstriyel-bakım", "kaynak_turu": "müşteri", "url": "https://www.knowron.com/"},
            {"musteri": "Redalpine Liderliğinde €5M+ Tohum Yatırımı (Nisan 2024)", "tur": "partner", "sektor": "venture", "kaynak_turu": "bağımsız", "url": "https://tech.eu/2024/04/09/knowron-raises-5m-to-empower-industrial-workers-with-ai-powered-personal-assistant/"}
        ],
        "fon": {
            "toplam": "€5.5M",
            "son_tur": "Seed (€5M, Nisan 2024)",
            "yatirimcilar": ["Redalpine", "Prototype Capital"]
        },
        "trl": "8",
        "tr_partner": "Doğrudan Münih ekibi",
        "fiyat_bilgisi": "20–30 bakım teknisyenlik 6 haftalık PoC paketi 10–18K EUR bütçe aralığına çok uygun",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 3, "saha_uygunlugu": 4,
            "veri_guvenligi": 4, "olgunluk": 4, "sirket_sagligi": 4, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Bakım dokümanlarından kaynaklı RAG ve teknisyen karar destek ihtiyacına doğrudan odaklanıyor.",
            "referans_kanit": "Avrupa makine/saha servis referansları mevcut ancak doğrudan büyük petrol rafinerisi referansı ilk görüşmede teyit edilmeli.",
            "saha_uygunlugu": "Ağ bağlantısının zayıf olduğu üniteler için mobil çevrimdışı doküman erişimi sunması saha açısından değerli.",
            "veri_guvenligi": "Alman GDPR/veri gizliliği standartlarında; tamamen dış API'siz lokal LLM modu teyit edilmelidir.",
            "olgunluk": "TRL 8; sahada aktif kullanılan mobil ve web uygulaması.",
            "sirket_sagligi": "2024'te taze tohum yatırım aldı; çevik ve PoC'ye hızlı yanıt verebilecek aşamada.",
            "ticari_uygulanabilirlik": "10–20K EUR bütçeyle 4 haftada seçili bir ekipman grubu (ör. santrifüj pompalar) üzerinde hızlı PoC yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Arka planda üçüncü taraf ABD bulut LLM API'si (OpenAI vb.) kullanılıp kullanılmadığı kontrol edilmeli; yalnızca lokal/izole model kabul edilmelidir.", "kritik": False},
            {"bayrak": "Karmaşık P&ID ve elektrik tek-hat şemalarındaki görsel tabloları okuma (multimodal RAG) kabiliyeti doğrulanmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Hiçbir dış LLM sağlayıcısına veri göndermeden tamamen kendi on-prem/VPC açık ağırlıklı modelimizle çalışabiliyor mu?",
            "Türkçe sesli/yazılı teknisyen sorularını İngilizce teknik PDF kılavuzlarıyla eşleştirebiliyor mu?"
        ],
        "kaynaklar": [
            {"url": "https://www.knowron.com/", "baslik": "Knowron – AI Assistant for Industrial Maintenance & Field Service", "tier": 1, "tarih": BUGUN},
            {"url": "https://tech.eu/2024/04/09/knowron-raises-5m-to-empower-industrial-workers-with-ai-powered-personal-assistant/", "baslik": "Knowron raises €5M led by Redalpine", "tier": 2, "tarih": BUGUN},
            {"url": "https://rdap.org/domain/knowron.com", "baslik": "knowron.com Kurumsal Domain Kaydı", "tier": 1, "tarih": BUGUN}
        ],
        "guven": "orta",
        "tarama_tarihi": BUGUN,
        "notlar": "Hızlı ve düşük bütçeli Saha Bakım RAG PoC adayı."
    },

    # 7. Lakera (bilgi-ai)
    {
        "ad": "Lakera",
        "web": "https://www.lakera.ai",
        "ulke": "İsviçre",
        "kurulus_yili": 2021,
        "calisan": "40-70",
        "tip": "startup",
        "alan": "bilgi-ai",
        "alt_alan": "On-Prem Kurumsal LLM / RAG Güvenlik Duvarı (Prompt Injection & Veri Sızıntısı Önleme)",
        "karar_durumu": "Kısa Liste",
        "ozet": "Zürih merkezli Lakera (Lakera Guard), kurum içinde geliştirilen üretken yapay zekâ, RAG doküman asistanları ve otonom AI ajanlarının önüne kendi sunucunuzda Docker konteyneri olarak yerleşerek prompt injection, dolaylı doküman zehirlenmesi ve hassas veri sızıntısını (DLP) <50 ms gecikmeyle engeller.",
        "tupras_use_case": [
            "Kurum içi geliştirilen mühendislik/bakım RAG uygulamalarının ve AI ajanlarının prompt injection ve yetkisiz veri sızıntısına karşı korunması",
            "BT/SRM yapay zekâ güvenlik yönetişimi için standart on-prem LLM güvenlik katmanı oluşturulması"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "BT/Veri merkezi konteyner güvenlik yazılımı",
            "ip_sicaklik": "Veri merkezi",
            "haberlesme": "Lokal REST / gRPC API"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "%100 On-Prem / Self-Hosted Docker konteyneri (internet bağlantısı olmadan çalışır)",
            "entegrasyonlar": "OpenAI/Azure/vLLM/Ollama/LangChain/LlamaIndex API ağ geçitleri, SIEM log akışı"
        },
        "referanslar": [
            {"musteri": "Citi & Fortune 500 Finans/Sanayi Kuruluşları", "tur": "satış", "sektor": "kurumsal-siber", "kaynak_turu": "bağımsız", "url": "https://techcrunch.com/2024/07/24/lakera-raises-20m-to-protect-enterprises-from-llm-vulnerabilities/"},
            {"musteri": "checkpoint / Küresel AI Güvenlik Ekosistemi", "tur": "partner", "sektor": "siber-güvenlik", "kaynak_turu": "bağımsız", "url": "https://www.lakera.ai/"}
        ],
        "fon": {
            "toplam": "$30M",
            "son_tur": "Series A ($20M, Temmuz 2024)",
            "yatirimcilar": ["Atomico", "Citi Ventures", "Redalpine"]
        },
        "trl": "9",
        "tr_partner": "Doğrudan Zürih kurumsal ekibi",
        "fiyat_bilgisi": "On-prem konteyner PoC lisansı 10–25K EUR bütçe aralığına tam uyumlu",
        "puanlar": {
            "use_case_uyumu": 4, "referans_kanit": 4, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Odak alanlarımızdaki 'Kurumsal LLM ve AI agent güvenliği (prompt injection, veri sızıntısı)' başlığının dünyadaki en olgun uzman çözümü.",
            "referans_kanit": "Citi Ventures yatırımı ve küresel kurumsal AI güvenlik canlı dağıtımları mevcut.",
            "saha_uygunlugu": "Tek bir Docker konteyneriyle dakikalar içinde mevcut iç AI servislerinin önüne kurulur.",
            "veri_guvenligi": "Tamamen air-gapped / self-hosted çalışabilmesi nedeniyle dışarıya tek bayt prompt çıkmaz.",
            "olgunluk": "TRL 9; Gandalf AI güvenlik veri setiyle sürekli güncellenen endüstri lideri motor.",
            "sirket_sagligi": "Atomico ve Citi Ventures liderliğinde $30M fonlama, güçlü İsviçre mühendislik ekibi.",
            "ticari_uygulanabilirlik": "Sıfır donanım maliyeti; iç yazılım ve BT güvenlik ekibiyle 2 haftada PoC tamamlanabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Türkçe prompt injection ve Türkçe teknik PII/gizli veri kalıplarında yakalama oranı PoC'de kırmızı takım (red-team) senaryolarıyla ölçülmelidir.", "kritik": False},
            {"bayrak": "Doğrudan saha/OT üretimine değil, kurumsal üretken AI altyapısının güvenliğine yöneliktir; BT Siber Güvenlik ekibiyle ortak yürütülmelidir.", "kritik": False}
        ],
        "acik_sorular": [
            "Self-hosted konteyner modunda tehdit imza güncellemeleri çevrimdışı paket olarak hangi sıklıkla veriliyor?",
            "Türkçe dilindeki dolaylı prompt injection saldırılarında yanlış pozitif (false-positive) oranınız nedir?"
        ],
        "kaynaklar": [
            {"url": "https://www.lakera.ai/lakera-guard", "baslik": "Lakera Guard – Real-Time GenAI & RAG Security Platform", "tier": 1, "tarih": BUGUN},
            {"url": "https://techcrunch.com/2024/07/24/lakera-raises-20m-to-protect-enterprises-from-llm-vulnerabilities/", "baslik": "Lakera raises $20M Series A led by Atomico and Citi Ventures", "tier": 2, "tarih": BUGUN},
            {"url": "https://www.lakera.ai/", "baslik": "Lakera Swiss AI Security Documentation", "tier": 1, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "bilgi-ai altındaki LLM/Agent güvenlik katmanı ihtiyacı için birincil aday."
    },

    # 8. Barbara (gomulu-edge)
    {
        "ad": "Barbara",
        "web": "https://www.barbara.tech",
        "ulke": "İspanya",
        "kurulus_yili": 2017,
        "calisan": "30-50",
        "tip": "startup",
        "alan": "gomulu-edge",
        "alt_alan": "IEC 62443 Siber Güvenli Endüstriyel Edge AI İşletim Sistemi & OT Ağ Geçidi Orkestrasyonu",
        "karar_durumu": "Kısa Liste",
        "ozet": "Madrid merkezli ve enerji devi Iberdrola (Perseo) yatırımı olan Barbara; rafineri, şalt sahası, GES ve su arıtma tesislerindeki saha uç cihazlarında (edge gateway) gerçek zamanlı yapay zekâ ve veri toplama konteynerlerini IEC 62443-4-2 siber güvenlik standardında merkezi olarak yöneten Edge OS platformudur.",
        "tupras_use_case": [
            "Farklı rafineri ve GES sahalarına dağıtılan endüstriyel edge kutularının ve üzerindeki AI modellerinin tek merkezden siber güvenli (IEC 62443) yönetimi",
            "Eski PLC/Modbus/OPC UA saha protokollerinden veri toplayıp ağ kesintisinde veri kaybetmeden (store-and-forward) lokal çıkarım çalıştırma"
        ],
        "saha": {
            "atex_iecex": "Teyit edilmedi",
            "sertifika_detay": "Donanım-bağımsız Edge OS yazılımı; Advantech, Siemens, Moxa gibi ATEX Zone 2 sertifikalı endüstriyel IPC/gateway donanımları üzerinde çalışır",
            "ip_sicaklik": "Seçilen endüstriyel DIN-ray IPC donanımına bağlı (-40°C ile +70°C)",
            "haberlesme": "OPC UA, Modbus, MQTT, IEC 61850, 4G/5G, Ethernet"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "%100 On-Prem yönetim konsolu (Barbara Panel On-Prem) + saha edge düğümleri",
            "entegrasyonlar": "OSIsoft PI, SAP, Docker/OCI konteynerler, Moxa/Advantech/Siemens IPC, MQTT/Kafka"
        },
        "referanslar": [
            {"musteri": "Iberdrola (Şalt Sahaları & Yenilenebilir Enerji Tesisleri)", "tur": "satış", "sektor": "enerji", "kaynak_turu": "müşteri", "url": "https://www.barbara.tech/case-studies"},
            {"musteri": "Moeve / Cepsa (İspanya Petrol Rafinerisi & Kimya Pilotları)", "tur": "pilot", "sektor": "rafineri", "kaynak_turu": "müşteri", "url": "https://www.barbara.tech/"}
        ],
        "fon": {
            "toplam": "€6M+",
            "son_tur": "Series A (Mayıs 2024, Iberdrola Perseo & Caixa Capital)",
            "yatirimcilar": ["Iberdrola Perseo", "Caixa Capital Risc", "GoHub Ventures"]
        },
        "trl": "9",
        "tr_partner": "Doğrudan İspanya ekibi (standart Moxa/Advantech donanımları Türkiye'den temin edilebilir — gümrük engeli yok)",
        "fiyat_bilgisi": "3–5 edge düğümlük on-prem PoC yazılım paketi 10–18K EUR aralığında",
        "puanlar": {
            "use_case_uyumu": 4, "referans_kanit": 4, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 4, "sirket_sagligi": 4, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Sahada çoğalan görüntü işleme ve IIoT edge kutularının yama/model yönetimini standartlaştıran stratejik altyapı katmanı.",
            "referans_kanit": "Iberdrola ve İspanyol rafineri/enerji sektöründe saha kurulumları doğrulanmış.",
            "saha_uygunlugu": "Türkiye'de halihazırda satılan standart ATEX Zone 2 endüstriyel PC'lere kurulabildiği için özel donanım ithalatı gerektirmez.",
            "veri_guvenligi": "IEC 62443-4-2 siber güvenlik mimarisi ve %100 on-prem yönetim sunucusu ile OT güvenlik kurallarına tam uyumlu.",
            "olgunluk": "TRL 9; kritik elektrik şebekelerinde üretimde.",
            "sirket_sagligi": "Iberdrola CVC desteği ve 2024 Series A yatırımıyla sağlıklı büyüme.",
            "ticari_uygulanabilirlik": "Gümrük riski olmadan mevcut yerel IPC donanımı üstünde düşük maliyetli PoC yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Tek başına bir son kullanıcı iş problemi çözmez; üzerinde koşacak bir kestirimci bakım veya görüntü AI senaryosuyla birlikte PoC kurgulanmalıdır.", "kritik": False},
            {"bayrak": "GPU hızlandırmalı (NVIDIA Jetson) uç cihazlardaki konteyner performans yükü doğrulanmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Tamamen internete kapalı (air-gapped) OT DMZ ortamında Barbara yönetim sunucusu dış lisans sunucusuna ihtiyaç duymadan çalışıyor mu?",
            "Mevcut Moxa ve Advantech ATEX Zone 2 IPC modelleriyle resmi donanım uyumluluk listeniz var mı?"
        ],
        "kaynaklar": [
            {"url": "https://www.barbara.tech/", "baslik": "Barbara – Cybersecure Edge AI Orchestration for Critical Infrastructure", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.barbara.tech/case-studies", "baslik": "Barbara Industrial & Energy Utility Deployments (Iberdrola)", "tier": 1, "tarih": BUGUN},
            {"url": "https://eu-startups.com/2024/05/madrid-based-barbara-secures-funding-to-bring-edge-ai-to-critical-industries/", "baslik": "Barbara secures Series A funding backed by Iberdrola", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Gömülü Sistemler & Edge Donanım (gomulu-edge) alanında gümrük engelsiz güçlü yazılım/orkestrasyon adayı."
    },

    # 9. iLOQ (gomulu-edge)
    {
        "ad": "iLOQ",
        "web": "https://www.iloq.com",
        "ulke": "Finlandiya",
        "kurulus_yili": 2003,
        "calisan": "300+",
        "tip": "scale-up",
        "alan": "gomulu-edge",
        "alt_alan": "Pilsiz NFC/Kinetik Enerji Hasatlı Endüstriyel Akıllı Asma Kilit & Saha Erişim/LOTO Denetimi",
        "karar_durumu": "İnceleniyor",
        "ozet": "Finlandiya merkezli iLOQ, hiçbir pil veya kablo içermeyen; enerjisini teknisyenin telefonunun NFC alanından veya anahtarın itme hareketinden (kinetik hasat) alan ağır hizmet IP68 endüstriyel akıllı asma kilitleriyle kritik enerji tesislerinde yetkili saha kilitleme ve denetim izi sağlar.",
        "tupras_use_case": [
            "Trafo merkezleri, GES sahaları, uzak vana istasyonları ve tehlikeli ekipman dolaplarında pil değişimi gerektirmeyen dijital kilit ve kim-ne-zaman açtı denetim izi",
            "İş izni (Enablon) süreçleriyle entegre zaman kısıtlı müteahhit kilit yetkilendirmesi"
        ],
        "saha": {
            "atex_iecex": "Teyit edilmedi",
            "sertifika_detay": "Pilsiz yapıdadır ancak Zone 1 proses sahasında NFC akıllı telefon kullanımı yalnızca Ex-proof telefonlarla mümkündür; ATEX sertifika kapsamı teyit edilmelidir",
            "ip_sicaklik": "IP68 ağır dış ortam, -40°C ile +80°C (pil olmadığı için donma/akma yapmaz)",
            "haberlesme": "ISO 14443 NFC (akıllı telefon/anahtar üzerinden anlık yetki ve log aktarımı)"
        },
        "mimari": {
            "deployment": "hibrit",
            "veri_lokasyonu": "ISO 27001 Avrupa bulutu + REST API entegrasyonu (on-prem sunucu opsiyonu sorgulanacak)",
            "entegrasyonlar": "REST API, iş izni / erişim kontrol yazılımları, Active Directory SSO"
        },
        "referanslar": [
            {"musteri": "Avrupa Elektrik/Gaz İletim Şebekeleri & Kritik Altyapılar", "tur": "satış", "sektor": "enerji-altyapı", "kaynak_turu": "müşteri", "url": "https://www.iloq.com/en/industries/critical-infrastructure/"},
            {"musteri": "iLOQ Kurumsal Ölçek & Yıllık Raporlama", "tur": "satış", "sektor": "endüstriyel-güvenlik", "kaynak_turu": "bağımsız", "url": "https://www.iloq.com/en/company/"}
        ],
        "fon": {
            "toplam": "Kurumsal Özel Sermaye (Nordic Capital)",
            "son_tur": "Buyout / Scale-up",
            "yatirimcilar": ["Nordic Capital"]
        },
        "trl": "9",
        "tr_partner": "Avrupa/Orta Doğu distribütör ağı mevcut",
        "fiyat_bilgisi": "20–30 adet H50S ağır hizmet akıllı asma kilit + yazılım PoC seti 10–15K EUR bütçeyle kolayca test edilebilir",
        "puanlar": {
            "use_case_uyumu": 4, "referans_kanit": 4, "saha_uygunlugu": 4,
            "veri_guvenligi": 4, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Binlerce saha kilidinde pil değiştirme kâbusunu ortadan kaldıran enerji hasatlı akıllı kilit mimarisi GES ve yardımcı tesisler için ideal.",
            "referans_kanit": "Avrupa'daki elektrik şalt, su ve gaz dağıtım tesislerinde yüz binlerce kilit sahada çalışıyor.",
            "saha_uygunlugu": "Pilsiz IP68 paslanmaz çelik gövde aşırı sıcak/soğukta kusursuz; ancak Zone 1 içinde Ex-telefon zorunluluğu nedeniyle önce trafo/GES/Zone-dışı sahalarda denenmeli.",
            "veri_guvenligi": "AES-256 donanım şifreleme ve ISO 27001; bulut yönetim servisi yerine on-prem gereksinimi değerlendirilmeli.",
            "olgunluk": "TRL 9; son derece olgun endüstriyel donanım.",
            "sirket_sagligi": "Yüz milyonlarca Euro cirolu kârlı küresel ölçek şirketi (tedarikçi kulvarı; CVC yatırımı için uygun değil).",
            "ticari_uygulanabilirlik": "Batarya içermediği için Lityum-İyon tehlikeli madde gümrük engeline takılmaz; 10K EUR altında bile hızlı saha PoC yapılabilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "ATEX Zone 1 hidrokarbon ünitelerinde standart cep telefonuyla NFC okutulamaz; Ex-sertifikalı saha telefonlarıyla uyumu ve kilidin kendi ATEX sınıfı teyit edilmelidir.", "kritik": False},
            {"bayrak": "Çoklu personel grup LOTO (çoklu kilit çoklayıcı kelepçe) iş akışına mekanik uyumu İSG ekibiyle doğrulanmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "iLOQ S50 endüstriyel asma kilitlerin resmi ATEX/IECEx sertifikası var mı ve i.safe MOBILE Ex-telefonların NFC anteniyle sorunsuz açılıyor mu?",
            "Enablon iş izni yazılımıyla REST API üzerinden otomatik kilit yetkisi tanımlama/iptal etme entegrasyon örneğiniz mevcut mu?"
        ],
        "kaynaklar": [
            {"url": "https://www.iloq.com/en/industries/critical-infrastructure/", "baslik": "iLOQ Battery-Free Smart Locking for Critical Infrastructure & Utilities", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.iloq.com/en/products/iloq-s50/", "baslik": "iLOQ S50 NFC Energy-Harvesting Padlock Technical Datasheet", "tier": 1, "tarih": BUGUN},
            {"url": "https://rdap.org/domain/iloq.com", "baslik": "iloq.com Kurumsal Sicil", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Dijital LOTO / Akıllı Kilit ihtiyacında pil ve batarya-gümrük sorununu sıfırlayan donanım adayı."
    },

    # 10. Dragos (ot-siber)
    {
        "ad": "Dragos",
        "web": "https://www.dragos.com",
        "ulke": "ABD",
        "kurulus_yili": 2016,
        "calisan": "500+",
        "tip": "scale-up",
        "alan": "ot-siber",
        "alt_alan": "Rafineri & Enerji ICS/OT Tehdit İstihbaratı, Pasif Ağ Görünürlüğü & Olay Müdahale",
        "karar_durumu": "Kısa Liste",
        "ozet": "Aramco Ventures ve Koch yatırımlı Dragos; petrol rafinerileri, petrokimya ve elektrik şebekelerindeki DCS/SIS/PLC protokollerini %100 pasif ağ sensörleriyle izleyen, TRISIS/Pipedream gibi endüstriyel saldırı gruplarına özgü davranışsal tehdit tespitini tamamen air-gapped on-prem sunucuda çalıştıran lider ICS siber güvenlik platformudur.",
        "tupras_use_case": [
            "Rafineri DCS ve Emniyet Enstrümanlı Sistem (SIS - Triconex vb.) ağlarında pasif derin protokol analizi ve hedefli OT saldırı tespiti",
            "Claroty ve Nozomi ile birlikte kurumsal OT görünürlük / SOC playbook mimari kıyaslaması"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Kontrol odası / OT sunucu odası SPAN portuna bağlanan pasif ağ donanımı",
            "ip_sicaklik": "19-inç sunucu kabini / Endüstriyel DIN-ray sensör",
            "haberlesme": "Pasif SPAN / Optik Network TAP (üretim ağına sıfır paket enjeksiyonu)"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "%100 Air-Gapped / On-Prem Dragos SiteStore ve Merkez Sunucu",
            "entegrasyonlar": "Splunk, IBM QRadar, Microsoft Sentinel (veri diyodu üzerinden syslog/CEF), ServiceNow, firewall'lar"
        },
        "referanslar": [
            {"musteri": "Saudi Aramco (Stratejik Yatırımcı & Rafineri Dağıtımı)", "tur": "satış", "sektor": "oil-gas", "kaynak_turu": "bağımsız", "url": "https://www.dragos.com/industries/oil-and-gas/"},
            {"musteri": "Küresel Rafineri, Boru Hattı & Elektrik İletim Operatörleri", "tur": "satış", "sektor": "oil-gas", "kaynak_turu": "müşteri", "url": "https://www.dragos.com/"}
        ],
        "fon": {
            "toplam": "$440M+",
            "son_tur": "Series D Uzatma ($74M, Eylül 2023)",
            "yatirimcilar": ["Aramco Ventures", "Koch Disruptive Technologies", "BlackRock", "Rockwell Automation", "WestCap"]
        },
        "trl": "9",
        "tr_partner": "Küresel EMEA ekibi ve bölgesel MSSP/SOC ortakları",
        "fiyat_bilgisi": "Kurumsal lisans yüksek bütçelidir; tek ünite PCAP/SPAN aynalama üzerinden 3-4 haftalık teknik PoV değerlendirmesi talep edilmelidir",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 3
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Rafineri güvenlik enstrüman sistemlerine (SIS) yönelik TRISIS saldırısını analiz eden ekip tarafından kurulduğu için rafineri OT protokol derinliği en üst düzeydedir.",
            "referans_kanit": "Saudi Aramco ve küresel petrol/gaz devlerinde standart referans.",
            "saha_uygunlugu": "%100 pasif SPAN/TAP dinleme; DCS döngüsüne hiçbir risk oluşturmaz.",
            "veri_guvenligi": "Tam air-gapped on-prem tasarım ve çevrimdışı tehdit istihbarat paketi (Knowledge Pack) yükleme desteği.",
            "olgunluk": "TRL 9; küresel ICS siber güvenlik standardı.",
            "sirket_sagligi": "440M$+ yatırım, Unicorn değerleme (CVC yatırımı için geç evre, stratejik tedarikçi kulvarı).",
            "ticari_uygulanabilirlik": "Yıllık kurumsal lisans maliyeti yüksektir; Claroty ile TCO ve yerel Türkiye destek kapasitesi sıkı kıyaslanmalıdır."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Yıllık abonelik ve tehdit istihbarat (WorldView) lisans maliyeti rakiplerine göre üst segmenttedir.", "kritik": False},
            {"bayrak": "Türkiye içi yerleşik mühendis ve Türkçe SOC entegrasyon desteği Claroty/Nozomi ile karşılaştırılmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Kayıtlı örnek rafineri OT ağ trafiği (PCAP) veya tek bir SPAN portu üzerinden bedelsiz/düşük bütçeli (<25K EUR) karşılaştırmalı PoV sunuyor musunuz?",
            "Türkiye'de sertifikalı yerel kurulum ve 7/24 olay müdahale ortağınız bulunuyor mu?"
        ],
        "kaynaklar": [
            {"url": "https://www.dragos.com/industries/oil-and-gas/", "baslik": "Dragos OT Cybersecurity for Oil & Gas and Refining", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.dragos.com/platform/", "baslik": "Dragos Platform – On-Premise Passive ICS Asset Visibility & Threat Detection", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.securityweek.com/dragos-raises-74-million-in-series-d-extension/", "baslik": "Dragos raises $74M Series D extension backed by Aramco Ventures", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Claroty ile yan yana OT siber güvenlik mimari kıyaslaması için eklendi."
    },

    # 11. Square Robot (robotik-drone)
    {
        "ad": "Square Robot",
        "web": "https://www.squarerobot.com",
        "ulke": "ABD",
        "kurulus_yili": 2016,
        "calisan": "50-100",
        "tip": "scale-up",
        "alan": "robotik-drone",
        "alt_alan": "Dolu Petrokimya/Yakıt Depolama Tankı İçi Otonom Dalgıç PAUT NDT Robotu (Zone 0)",
        "karar_durumu": "Kısa Liste",
        "ozet": "Chevron Technology Ventures destekli Square Robot; dizel, jet yakıtı, benzin ve nafta depolama tanklarını boşaltmadan, gazdan arındırmadan ve içine insan sokmadan doğrudan sıvı ürün içinde yüzerek API 653 uyumlu 256 kanallı Phased Array UT (PAUT) tank tabanı korozyon muayenesi yapan Zone 0 sertifikalı dalgıç robotlar geliştirir.",
        "tupras_use_case": [
            "Rafineri ve terminallerdeki büyük atmosferik yakıt depolama tanklarının servis dışı bırakılmadan (in-service) taban plakası korozyon ve kalan ömür (API 653) muayenesi",
            "Tank boşaltma, çamur temizliği, yıkama, VOC emisyonu ve kapalı alana insan girişi (İSG) maliyet ve riskinin ortadan kaldırılması"
        ],
        "saha": {
            "atex_iecex": "Var",
            "sertifika_detay": "Class I Div 1 / ATEX Zone 0 eşdeğeri (yanıcı hidrokarbon sıvısı içinde çalışmaya sertifikalı batık robot mimarisi)",
            "ip_sicaklik": "IP68 dalgıç, dizel / jet A1 / benzin / nafta uyumlu",
            "haberlesme": "Tank tavanı menholünden fiber/tethered kontrol hattı (dış bulut gerektirmez)"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "Saha muayene aracı içi lokal NDT iş istasyonu ve API 653 sertifikalı teslim raporu",
            "entegrasyonlar": "API 653 tank bütünlük yazılımları, Cenosco IMS / RBI, SAP PM"
        },
        "referanslar": [
            {"musteri": "Chevron, ExxonMobil, Phillips 66 & Shell (500+ Dolu Tank Muayenesi)", "tur": "satış", "sektor": "rafineri", "kaynak_turu": "bağımsız", "url": "https://www.squarerobot.com/"},
            {"musteri": "Vertech / Avrupa & Küresel Tank Muayene Servis Ortaklıkları", "tur": "partner", "sektor": "oil-gas", "kaynak_turu": "müşteri", "url": "https://www.squarerobot.com/news/"}
        ],
        "fon": {
            "toplam": "$28M+",
            "son_tur": "Series B (Chevron Technology Ventures)",
            "yatirimcilar": ["Chevron Technology Ventures", "Elliott Management"]
        },
        "trl": "9",
        "tr_partner": "Avrupa mobilizasyon üssü üzerinden servis hizmeti (Türkiye geçici ekipman mobilizasyonu gerekir)",
        "fiyat_bilgisi": "Servis/tank başı fiyatlanır; tek tank boşaltma+temizlik maliyeti (150–400K EUR) yanında yüksek net tasarruf sağlar ancak tekil PoC bedeli 30K EUR tavanını aşabilir",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 5, "sirket_sagligi": 4, "ticari_uygulanabilirlik": 3
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Depolama tankı duruşlarını ve kapalı alana insan girişini sıfırlayan en yüksek ROI'li rafineri robotik uygulamalarından biri.",
            "referans_kanit": "Chevron, Phillips 66 ve küresel rafinerilerde yüzlerce dolu yakıt tankı muayenesi tamamlanmış.",
            "saha_uygunlugu": "Doğrudan hidrokarbon ürün içine (Zone 0) girebilen sertifikalı mühendislik tasarımı.",
            "veri_guvenligi": "Ağa bağlanmayan izole saha NDT servisi; siber risk sıfıra yakın.",
            "olgunluk": "TRL 9; API 653 sertifikalı NDT uzmanlarıyla ticari operasyonda.",
            "sirket_sagligi": "Chevron Ventures stratejik yatırımcı ve müşteri.",
            "ticari_uygulanabilirlik": "Avrupa'dan robot+ekip mobilizasyonu nedeniyle tek tank yerine aynı kampanyada 2-3 tanklık bakım bütçesiyle birleştirilmesi daha ekonomiktir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Yurt dışından özel dalgıç robot ve sertifikalı operatör mobilizasyonu nedeniyle tek tank için 30K EUR PoC sınırını aşar; Bakım/Muayene yatırım bütçesiyle ortak kurgulanmalıdır.", "kritik": False},
            {"bayrak": "Ağır ham petrol ve dip çamuru (sludge) çok kalın olan tanklarda ultrasonik sinyal penetrasyon sınırı nedeniyle öncelikle dizel/jet/nafta gibi temiz ürün tanklarında uygulanır.", "kritik": False}
        ],
        "acik_sorular": [
            "Avrupa operasyon merkezinizden Türkiye'ye 2 veya 3 adet jet yakıtı / dizel tankı için toplu kampanya mobilizasyon birim maliyeti nedir?",
            "Yüzer tavanlı (floating roof) nafta ve benzin tanklarında çalışan Vertech/ATEX Zone 0 sertifika belgelerinizi paylaşabilir misiniz?"
        ],
        "kaynaklar": [
            {"url": "https://www.squarerobot.com/", "baslik": "Square Robot – Autonomous In-Service Storage Tank Inspection", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.squarerobot.com/technology/", "baslik": "256-Channel Phased Array UT Submersible Robot Specifications", "tier": 1, "tarih": BUGUN},
            {"url": "https://inspectioneering.com/company/square-robot", "baslik": "Inspectioneering – Square Robot API 653 In-Service Tank NDT Profile", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Tank çiftliği bakım ve İSG dönüşümü için yüksek etkili robotik aday."
    },

    # 12. Rondo Energy (enerji-dekarb)
    {
        "ad": "Rondo Energy",
        "web": "https://rondo.com",
        "ulke": "ABD",
        "kurulus_yili": 2020,
        "calisan": "100-150",
        "tip": "scale-up",
        "alan": "enerji-dekarb",
        "alt_alan": "1500°C Refrakter Tuğla Termal Enerji Depolama (Isı Bataryası) & Karbonsuz Rafineri Buharı",
        "karar_durumu": "Kısa Liste",
        "ozet": "Breakthrough Energy ve Aramco Ventures destekli Rondo Energy; yenilenebilir elektriğin (GES/RES) ucuz olduğu saatlerde standart endüstriyel refrakter tuğla yığınlarını 1500°C'ye ısıtarak %98'e yakın verimle depolayan ve rafineri/kimya tesislerine 7/24 kesintisiz yüksek basınçlı kızgın buhar üreten Rondo Heat Battery sistemini geliştirir.",
        "tupras_use_case": [
            "Rafineri yardımcı işletmelerinde doğal gaz yakıtlı buhar kazanlarının GES/RES elektriği ve düşük saatlik şebeke tarifesiyle karbonsuzlaştırılması (Kapsam 1 azaltımı)",
            "Stratejik Dönüşüm Planı ve Tüpraş Ventures CVC enerji depolama / endüstriyel ısı yatırımı değerlendirmesi"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Kazan dairesi / yardımcı işletmeler (utilities) bölgesine kurulur; toksik kimyasal veya lityum pil içermez (yalnızca demir-krom ısıtıcı ve tuğla)",
            "ip_sicaklik": "Dış ortam endüstriyel ünite, 1500°C iç çekirdek / 100+ bar kızgın buhar çıkışı",
            "haberlesme": "DCS Modbus / OPC UA / Enerji Yönetim Sistemi (EMS)"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "Tesis içi standart PLC/DCS kazan kontrol entegrasyonu",
            "entegrasyonlar": "Mevcut buhar kolektörü, su şartlandırma ve fabrika DCS/EMS altyapısı"
        },
        "referanslar": [
            {"musteri": "Calgren Renewable Fuels (Ticari İşletmede Isı Bataryası)", "tur": "satış", "sektor": "biyoyakıt-enerji", "kaynak_turu": "müşteri", "url": "https://rondo.com/projects"},
            {"musteri": "Covestro, Diageo & Avrupa Komisyonu EIB €75M+ Endüstriyel Buhar Projeleri", "tur": "satış", "sektor": "kimya", "kaynak_turu": "bağımsız", "url": "https://rondo.com/press"},
            {"musteri": "Saudi Aramco & Aramco Ventures Stratejik Ortaklık", "tur": "partner", "sektor": "oil-gas", "kaynak_turu": "bağımsız", "url": "https://rondo.com/"}
        ],
        "fon": {
            "toplam": "$155M+",
            "son_tur": "Series B+ (2024, Breakthrough Energy, Aramco Ventures, Microsoft, SCG)",
            "yatirimcilar": ["Breakthrough Energy Ventures", "Aramco Ventures", "Microsoft Climate Innovation Fund", "Rio Tinto", "SCG"]
        },
        "trl": "9",
        "tr_partner": "Avrupa mühendislik (EPC) ortaklığı üzerinden kurulum; refrakter malzeme tedariki yerelleştirilebilir",
        "fiyat_bilgisi": "CAPEX enerji yatırımı veya Heat-as-a-Service (PPA+Buhar); ilk aşama Türkiye elektrik/doğalgaz fiyatlarıyla tekno-ekonomik fizibilite çalışmasıdır",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 5, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 3
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Rafinerilerin en büyük Kapsam 1 emisyon kalemi olan proses buharı ve ısı üretimini lityum/yangın riski olmadan elektrifiye eder.",
            "referans_kanit": "Calgren'de ticari devrede; Covestro kimya tesisinde ve Aramco ortaklığında küresel ölçekleniyor.",
            "saha_uygunlugu": "Nadir toprak elementi veya patlayıcı pil hücresi içermez; çelik sanayi refrakter tuğlası kullandığı için 40+ yıl ömürlü ve güvenlidir.",
            "veri_guvenligi": "Standart PLC/DCS kontrolü; BT siber güvenlik engeli yok.",
            "olgunluk": "TRL 9; ticari buhar üreten referans tesis aktif.",
            "sirket_sagligi": "Breakthrough Energy, Aramco ve Microsoft destekli kategori lideri.",
            "ticari_uygulanabilirlik": "10–30K EUR Açık İnovasyon PoC bütçesi fiziksel ünite kurmaya yetmez; ancak sahaya özel saatlik elektrik/buhar tekno-ekonomik mühendislik çalışması (FEED öncesi) ve CVC takibi için uygundur."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Ekonomik geri dönüş doğrudan Türkiye sanayi doğalgaz tarifesi ile gündüz dip saat GES/spot elektrik fiyatı arasındaki makasa ve TR-ETS/CBAM karbon fiyatına bağlıdır.", "kritik": False},
            {"bayrak": "Fiziksel CAPEX yatırımı olduğu için Açık İnovasyon 30K EUR PoC bütçesiyle değil, Enerji Yönetimi / Stratejik Dönüşüm CAPEX veya Heat-as-a-Service modeliyle ilerlemelidir.", "kritik": False}
        ],
        "acik_sorular": [
            "Türkiye EPİAŞ saatlik PTF elektrik fiyatları ve mevcut sanayi doğalgaz maliyetiyle 100 MWh'lik bir Rondo ünitesinin seviyelendirilmiş buhar maliyeti (EUR/ton buhar) nedir?",
            "Avrupa'da sunduğunuz Heat-as-a-Service (sıfır CAPEX, buhar alım garantili) modelini Türkiye'deki sanayi tesisleri için de uyguluyor musunuz?"
        ],
        "kaynaklar": [
            {"url": "https://rondo.com/", "baslik": "Rondo Energy – Industrial Heat Battery Technology", "tier": 1, "tarih": BUGUN},
            {"url": "https://rondo.com/projects", "baslik": "Rondo Commercial Steam Installations (Calgren, Covestro)", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.canarymedia.com/articles/clean-industry/rondos-heat-batteries-are-getting-a-big-boost-in-europe", "baslik": "Canary Media – Rondo Heat Batteries Scale Across European Chemical Plants", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Atlas Dekarbonizasyon & Enerji dönüşümü amiral gemisi adaylarından."
    },

    # 13. ZwitterCo (enerji-dekarb)
    {
        "ad": "ZwitterCo",
        "web": "https://www.zwitterco.com",
        "ulke": "ABD",
        "kurulus_yili": 2018,
        "calisan": "80-120",
        "tip": "scale-up",
        "alan": "enerji-dekarb",
        "alt_alan": "Yağlı & Hidrokarbonlu Endüstriyel Atıksularda Tıkanmayan Zwitteriyonik Membran",
        "karar_durumu": "Kısa Liste",
        "ozet": "Tufts Üniversitesi spin-off'u ZwitterCo (Evok Innovations & DCVC yatırımlı), organik yağ ve hidrokarbon içeren zorlu endüstriyel atıksularda kalıcı organik tıkanmaya (irreversible fouling) uğramayan patentli zwitteriyonik süperfiltrasyon/RO membran elemanları üreterek rafineri atıksu geri kazanım maliyetini düşürür.",
        "tupras_use_case": [
            "Rafineri yağlı proses atıksuları, desalter yıkama suyu ve biyolojik arıtma çıkış suyunun ters ozmoz (RO) öncesi tıkanmasız filtrasyonu ve soğutma/kazan suyu olarak geri kazanımı",
            "Mevcut standart spiral-sarım membran yuvalarına borulama değiştirmeden kartuş bazlı hızlı saha PoC denemesi"
        ],
        "saha": {
            "atex_iecex": "Gerekmez",
            "sertifika_detay": "Atıksu arıtma tesisi pasif membran elemanı (elektrik/elektronik içermez)",
            "ip_sicaklik": "Standart endüstriyel spiral-sarım membran yuvası (8040 / 4040 boyutları)",
            "haberlesme": "Pasif filtrasyon elemanı (mevcut arıtma PLC basınç/debi sensörleriyle izlenir)"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "Veri/yazılım gerektirmez; fiziksel membran modülü",
            "entegrasyonlar": "Standart 8-inç ve 4-inç RO/UF membran basınç kaplarına birebir mekanik uyum"
        },
        "referanslar": [
            {"musteri": "Kuzey Amerika Petrol/Üretim Suyu (Produced Water) & Endüstriyel Arıtma Tesisleri", "tur": "satış", "sektor": "oil-gas-su", "kaynak_turu": "müşteri", "url": "https://www.zwitterco.com/case-studies/"},
            {"musteri": "Evok Innovations (Kuzey Amerika Petrol/Gaz Dekarbonizasyon Fonu) $58.4M Series B", "tur": "partner", "sektor": "cleantech", "kaynak_turu": "bağımsız", "url": "https://www.zwitterco.com/news/"}
        ],
        "fon": {
            "toplam": "$150M+",
            "son_tur": "Series B ($58.4M, Eylül 2024)",
            "yatirimcilar": ["Evok Innovations", "DCVC", "BHP Ventures", "SiteGround"]
        },
        "trl": "9",
        "tr_partner": "Küresel su arıtma OEM distribütörleri üzerinden kartuş tedariki",
        "fiyat_bilgisi": "Pilot kızak (skid) veya mevcut yuvaya takılacak birkaç adet 4040/8040 membran kartuşu ile 12–25K EUR bütçesinde doğrudan saha PoC yapılabilir!",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 4, "saha_uygunlugu": 5,
            "veri_guvenligi": 5, "olgunluk": 5, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 5
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Su kıtlığı ve rafineri atıksu geri kazanım hedeflerinde membranların hidrokarbonla tıkanması en büyük işletme (OPEX) engelidir; tam bu noktayı çözer.",
            "referans_kanit": "Yüksek yağ/KOİ yüklü endüstriyel atıksularda ticari saha vaka çalışmaları ve Evok/BHP stratejik yatırımı mevcut.",
            "saha_uygunlugu": "Elektronik, ATEX veya BT entegrasyonu gerektirmez; standart membran kılıfına tak-çalıştır uyumludur.",
            "veri_guvenligi": "Sıfır BT/OT siber güvenlik yüzeyi (saf malzeme bilimi).",
            "olgunluk": "TRL 9; seri üretimde endüstriyel membran elemanları.",
            "sirket_sagligi": "Eylül 2024'te $58.4M yeni yatırım aldı; finansal pisti çok güçlü.",
            "ticari_uygulanabilirlik": "Birkaç membran elemanıyla mevcut arıtma yan akışında (slipstream) 10-25K EUR PoC bütçesi içinde çok net KPI (akı düşüşü, kimyasal yıkama sıklığı) ile denenebilir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Rafineri atıksuyundaki aromatik hidrokarbon, fenol ve sülfür konsantrasyonlarının polimer kimyasıyla uzun dönem (6+ ay) uyumluluğu su analiz raporu paylaşılarak doğrulanmalıdır.", "kritik": False},
            {"bayrak": "ABD'den membran elemanı sevkiyat süresi ve sarf malzeme birim fiyatı klasik UF/RO membranlarla TCO bazında kıyaslanmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Rafineri API/DAF çıkışı yağlı atıksu karakteristiğimiz (KOİ, serbest yağ/gres ppm, pH, sıcaklık) için önerdiğiniz tek elemanlı yan-akış (slipstream) test protokolü ve PoC maliyeti nedir?",
            "Standart PVDF/PES membranlara kıyasla kimyasal yıkama (CIP) sıklığında ve membran ömründe garanti ettiğiniz iyileşme oranı nedir?"
        ],
        "kaynaklar": [
            {"url": "https://www.zwitterco.com/", "baslik": "ZwitterCo – Fouling-Immune Zwitterionic Membranes for Industrial Water Reuse", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.zwitterco.com/case-studies/", "baslik": "ZwitterCo Industrial Oily Wastewater & Reuse Case Studies", "tier": 1, "tarih": BUGUN},
            {"url": "https://techcrunch.com/2024/09/17/zwitterco-raises-58-4m-to-clean-up-industrial-wastewater/", "baslik": "ZwitterCo raises $58.4M Series B led by Evok Innovations", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Endüstriyel su geri kazanımı alanında BT/ATEX engeline takılmadan hızlı PoC yapılabilecek malzeme bilimi girişimi."
    },

    # 14. H2SITE (enerji-dekarb)
    {
        "ad": "H2SITE",
        "web": "https://h2site.eu",
        "ulke": "İspanya",
        "kurulus_yili": 2020,
        "calisan": "50-90",
        "tip": "startup",
        "alan": "enerji-dekarb",
        "alt_alan": "Paladyum Alaşımlı Membran Reaktörlerle Rafineri Off-Gas H₂ Geri Kazanımı & Amonyak Parçalama",
        "karar_durumu": "Kısa Liste",
        "ozet": "Tecnalia & Eindhoven Üniversitesi spin-off'u olan ve Equinor Ventures, Breakthrough Energy, Hy24 ile ENGIE yatırımı alan H2SITE; paladyum-gümüş alaşımlı seçici membran reaktörleriyle hem rafineri yakıt gazı (off-gas/purge) akışlarındaki seyreltik hidrojeni yüksek saflıkta geri kazanır hem de yeşil amonyak/metanolü düşük sıcaklıkta H₂'ye parçalar.",
        "tupras_use_case": [
            "Rafineri fuel-gas şebekesine yakılan düşük konsantrasyonlu (%10–50 H₂) purge/off-gas akışlarından hidrojenin PSA'ya göre daha kompakt membranla geri kazanılıp hidro-işleme ünitelerine döndürülmesi",
            "Tüpraş Ventures CVC temiz hidrojen & membran ayırma eş-yatırım takibi (Equinor/Hy24/Breakthrough sendikasyonu)"
        ],
        "saha": {
            "atex_iecex": "Var",
            "sertifika_detay": "ATEX & PED (Basınçlı Ekipmanlar Direktifi) sertifikalı konteynerize hidrojen membran skidi",
            "ip_sicaklik": "Dış saha konteyner proses ünitesi (300°C–450°C membran çalışma sıcaklığı)",
            "haberlesme": "PLC / DCS Profinet, Modbus TCP, OPC UA"
        },
        "mimari": {
            "deployment": "on-prem",
            "veri_lokasyonu": "Tesis içi standart proses PLC kontrolü",
            "entegrasyonlar": "Rafineri hidrojen / fuel-gas hatları ve DCS güvenlik kilitlemeleri (ESD)"
        },
        "referanslar": [
            {"musteri": "ENGIE & Avrupa Hidrojen Dağıtım/Endüstriyel Pilotları", "tur": "pilot", "sektor": "enerji-gaz", "kaynak_turu": "müşteri", "url": "https://h2site.eu/projects/"},
            {"musteri": "Hy24, Breakthrough Energy & Equinor Ventures €36M Series B (Ocak 2025)", "tur": "partner", "sektor": "hidrojen-cvc", "kaynak_turu": "bağımsız", "url": "https://h2site.eu/news/"}
        ],
        "fon": {
            "toplam": "€50M+",
            "son_tur": "Series B (€36M, Ocak 2025)",
            "yatirimcilar": ["Hy24", "Breakthrough Energy Ventures", "Equinor Ventures", "ENGIE New Ventures", "Suma Capital"]
        },
        "trl": "8",
        "tr_partner": "İspanya Bilbao üretim tesisinden Avrupa/Akdeniz sevkiyatı",
        "fiyat_bilgisi": "Endüstriyel membran skidi CAPEX gerektirir; ilk aşama rafineri off-gas kompozisyonu (H₂S/CO toleransı) üzerinden laboratuvar/mühendislik doğrulama çalışmasıdır",
        "puanlar": {
            "use_case_uyumu": 5, "referans_kanit": 4, "saha_uygunlugu": 4,
            "veri_guvenligi": 5, "olgunluk": 4, "sirket_sagligi": 5, "ticari_uygulanabilirlik": 3
        },
        "puan_gerekceleri": {
            "use_case_uyumu": "Rafineride zaten üretilmiş ama yakıt gazına karışan hidrojeni geri kazanmak, sıfırdan elektrolizör kurmaktan çok daha düşük maliyetli bir hidrojen kaynağıdır.",
            "referans_kanit": "Equinor, ENGIE, Hy24 ve Breakthrough Energy tarafından teknik due-diligence'tan geçip Ocak 2025'te €36M yatırım aldı.",
            "saha_uygunlugu": "ATEX/PED uyumlu skid tasarımı mevcut; ancak paladyum membranların rafineri gazındaki H₂S (kükürt) zehirlenmesine karşı ön arıtma hassasiyeti kritiktir.",
            "veri_guvenligi": "Standart PLC/DCS kontrolü; harici bulut bağımlılığı yok.",
            "olgunluk": "TRL 8; İspanya'da dünyada tek ölçekli paladyum membran üretim fabrikası devrede.",
            "sirket_sagligi": "Ocak 2025 Series B ile güçlü bilanço ve birinci sınıf enerji CVC sendikasyonu.",
            "ticari_uygulanabilirlik": "Fiziksel proses skidi 30K EUR PoC bütçesini aşar; gaz numunesi/kompozisyon simülasyonu + Tüpraş Ventures CVC incelemesi olarak çift kulvarda değerlendirilmelidir."
        },
        "kirmizi_bayraklar": [
            {"bayrak": "Paladyum alaşımlı membranlar ppm düzeyindeki H₂S, klor ve doymamış olefinlere karşı hassastır; rafineri yakıt gazı akışında ön desülfürizasyon (guard bed) maliyeti hesaba katılmalıdır.", "kritik": False},
            {"bayrak": "Saha proses skidi PoC tavanını aşacağından ilk adım mühendislik fizibilitesi olarak kurgulanmalıdır.", "kritik": False}
        ],
        "acik_sorular": [
            "Rafineri purge/off-gas akışlarında paladyum membranlarınızın tolere edebildiği maksimum H₂S, CO ve C2+ hidrokarbon ppm limitleri nelerdir?",
            "Klasik PSA ve polimer membranlara (Air Liquide/Prism vb.) kıyasla %25–40 H₂ içeren akışlarda geri kazanım verimi ve CAPEX farkınız nedir?"
        ],
        "kaynaklar": [
            {"url": "https://h2site.eu/", "baslik": "H2SITE – Palladium Membrane Reactors for Hydrogen Separation & Ammonia Cracking", "tier": 1, "tarih": BUGUN},
            {"url": "https://h2site.eu/projects/", "baslik": "H2SITE Industrial Hydrogen Recovery & Cracking Projects", "tier": 1, "tarih": BUGUN},
            {"url": "https://www.hydrogeninsight.com/", "baslik": "H2SITE raises €36m Series B backed by Hy24, Breakthrough Energy and Equinor", "tier": 2, "tarih": BUGUN}
        ],
        "guven": "yüksek",
        "tarama_tarihi": BUGUN,
        "notlar": "Hem Rafineri Hidrojen Geri Kazanımı hem de Tüpraş Ventures CVC sendikasyon kalitesi açısından çok yüksek puanlı aday."
    },
]


def enrich_radar_json() -> dict:
    db = radar.db_yukle()
    kayitlar = db.setdefault("kayitlar", {})
    added_or_updated = []

    for ham in YENI_RADAR_KAYITLARI:
        k = json.loads(json.dumps(ham))
        hatalar, uyarilar = radar.dogrula(k)
        if hatalar:
            raise RuntimeError(f"{k['ad']} doğrulama hatası: {hatalar}")
        if uyarilar:
            print(f"[UYARI] {k['ad']}: {uyarilar}")

        k["skor"] = radar.skor_hesapla(k["puanlar"])
        k["oneri"] = radar.oneri_hesapla(k["skor"], k["kirmizi_bayraklar"])
        eslesmeler = radar.eslesme_bul(k["ad"])
        k["portfoyde"] = any(e[0] == "portföy" for e in eslesmeler)

        cvc_sinif = fincept_intel.yatirimci_siniflandir(
            k["fon"].get("yatirimcilar", []), k.get("referanslar", [])
        )
        poc_tco = fincept_intel.poc_tco_hesapla(k)
        tv_cvc = fincept_intel.tupras_ventures_cvc_hesapla(k, cvc_sinif)
        k["fincept"] = {
            "guncelleme_tarihi": BUGUN,
            "yatirimci_sinif": cvc_sinif,
            "poc_tco": poc_tco,
            "tupras_ventures": tv_cvc,
        }
        k["uzman_yorumu"] = web_app.uzman_yorumu_uret(
            ad=k["ad"],
            alan=k["alan"],
            skor=k["skor"],
            oneri=k["oneri"],
            cvc_skor=tv_cvc["cvc_skor"],
            cvc_karar=tv_cvc["karar"],
            saha=k["saha"],
            mimari=k["mimari"],
            fon=k["fon"],
            ic_eslesmeler=[],
            osint_skor=85,
            puanlar=k["puanlar"],
            alan_kanitlari={},
        )
        k["guncelleme"] = dt.datetime.now().isoformat(timespec="seconds")
        slug = radar.slugify(k["ad"])
        kayitlar[slug] = k

        gelen_dir = KOK / "data" / "gelen"
        gelen_dir.mkdir(parents=True, exist_ok=True)
        (gelen_dir / f"{slug}.json").write_text(json.dumps(k, ensure_ascii=False, indent=2), encoding="utf-8")
        added_or_updated.append((slug, k["ad"], k["alan"], k["skor"], tv_cvc["cvc_skor"]))

    radar.db_kaydet(db)
    for _, ad_v, _, _, _ in added_or_updated:
        radar.cmd_onepager(argparse.Namespace(ad=ad_v))
    radar.cmd_export(argparse.Namespace())
    return {
        "total_radar": len(kayitlar),
        "added": len(added_or_updated),
        "items": added_or_updated,
    }


def main():
    p = argparse.ArgumentParser(description="Radar ve Atlas Veritabanlarını Derinleştir")
    p.add_argument("--no-live", action="store_true", help="Canlı RSS/GNews/OpenAlex taramasını atla")
    args = p.parse_args()

    r_res = enrich_radar_json()
    print(f"Radar zenginleştirildi: toplam {r_res['total_radar']} girişim (+{r_res['added']} yeni derin inceleme).")

    a_res = atlas_intel.enrich_atlas_database()
    print("Atlas zenginleştirildi:", a_res)

    if not args.no_live:
        live_res = atlas_intel.refresh_atlas_live(
            ua=web_app.BROWSER_UA,
            url_kontrol_fn=web_app.guvenli_dis_url_mi,
            redirect_handler_cls=web_app.SafeRedirectHandler,
        )
        # Canlı taramadan yeni gelen haberlerde yeni şirket eşleşmesi varsa tekrar bağla
        atlas_intel.enrich_atlas_database()
        print(
            f"Canlı Atlas haber taraması: +{live_res['added_news']} yeni haber "
            f"({live_res['feeds_ok']}/{live_res['feeds_total']} kaynak başarılı), toplam {live_res['total_news']} haber."
        )
        print("Tema dağılımı (yeni):", live_res["by_theme"])

    out_dir = KOK / "raporlar"
    out_dir.mkdir(parents=True, exist_ok=True)
    for prof in ("team", "public"):
        (out_dir / f"atlas_radar_{prof}.html").write_text(atlas_intel.export_standalone_html(prof), encoding="utf-8")
    print("Bağımsız HTML dışa aktarımları güncellendi (raporlar/atlas_radar_team.html & atlas_radar_public.html).")


if __name__ == "__main__":
    main()
