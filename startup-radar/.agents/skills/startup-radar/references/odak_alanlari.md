# Odak Alanları (Taksonomi)

`alan` alanında aşağıdaki kodlardan **biri** kullanılır. Anahtar kelimeler keşif sorguları içindir.

| Kod | Alan | Alt alanlar / anahtar kelimeler (EN) | Rafineri use case örnekleri |
|-----|------|--------------------------------------|-----------------------------|
| `endustriyel-ai` | Endüstriyel AI & proses optimizasyonu | predictive maintenance, asset performance management (APM), anomaly detection, root cause analysis agent, closed-loop AI optimization, hybrid/physics-informed ML, process simulation, industrial copilot, industrial DataOps | Kompresör/pompa arıza tahmini, ünite optimizasyonu, enerji tüketimi azaltma, operatör asistanı |
| `bilgi-ai` | Kurumsal & bakım bilgisi AI / agent | maintenance knowledge assistant, RAG for technical documents, frontline worker AI, document AI, AI agent security / red teaming, LLM guardrails | Bakım dokümanlarına doğal dille erişim, rapor otomasyonu, agent güvenlik testleri |
| `goruntu-ai` | Görüntü işleme & video analitiği | industrial computer vision, optical gas imaging (OGI) AI, leak detection camera, PPE/HSE video analytics, thermal imaging AI, visual inspection AI | Gaz kaçağı tespiti, İSG ihlal tespiti, yanma/flare izleme, ekipman tanıma |
| `iiot-sensor` | Endüstriyel IoT & kablosuz sensörler | wireless valve position sensor, vibration sensor, corrosion under insulation (CUI) monitoring, wall thickness monitoring, steam trap monitoring, acoustic leak sensor, WirelessHART, LoRaWAN, ISA100, energy harvesting sensor | Manuel vana izleme, CUI, buhar kapanı, emniyet ventili sızıntısı, flowmeter |
| `gomulu-edge` | Gömülü sistemler & edge donanım | intrinsically safe electronics, ATEX edge gateway, smart padlock / lockout-tagout (LOTO) digital, energy harvesting, industrial edge computing, private 5G/LTE | Dijital kilit/LOTO, tapa izleme, Ex gateway, edge AI kutusu |
| `robotik-drone` | Robotik, drone & otonom inspeksiyon | confined space inspection drone, explosion-proof robot, ATEX legged robot, autonomous inspection robot, crawler robot pipe/tank, scaffolding robot, bolting/flange robot, drone-in-a-box, BVLOS | Tank içi muayene, otonom devriye (gaz/termal/akustik), boru crawler, iskele/flanş işleri |
| `dijital-ikiz-3d` | 3D tarama, dijital ikiz & mühendislik verisi | laser scanning to digital twin, P&ID digitization AI, photogrammetry, engineering data management, intelligent digital twin | Ünite 3D modeli, P&ID etiketleme, as-built doğrulama |
| `ot-siber` | OT/ICS siber güvenlik | OT asset inventory, ICS threat detection, PLC configuration management, IEC 62443 compliance, secure remote access OT, data diode, power grid cyber | Varlık envanteri, PLC değişiklik takibi, uzak erişim güvenliği |
| `ndt-muayene` | NDT, muayene & bütünlük yönetimi | permanently installed UT sensors, eddy current array, crack growth prediction, risk based inspection (RBI) software, guided wave, acoustic emission, inspection data management AI | Et kalınlığı izleme, çatlak ömür tahmini, RBI, muayene veri yönetimi |
| `enerji-dekarb` | Enerji & dekarbonizasyon dijital çözümleri (ikincil) | industrial heat pump / electric steam, solar PV performance analytics, energy management AI, Scope 1-2 emissions software, methane monitoring, water treatment tech | GES verimi, buhar elektrifikasyonu, emisyon raporlama, su geri kazanımı |

## Alan dışı ama not edilebilir
Biyoteknoloji, malzeme kimyası, katalizör, hidrojen üretim donanımı vb. kullanıcı özellikle istemedikçe
taranmaz; rastlanırsa `notlar` alanına "alan dışı" diye yazılır.

## Startup tanımı
Genel kural: 2010 sonrası kurulmuş, bağımsız, ürün odaklı şirket (startup veya scale-up).
Kurumsal oyuncular (Siemens, Honeywell, Claroty gibi olgun şirketler) yalnız kullanıcı isterse veya
kıyas için `notlar` alanında "kurumsal/scale-up" etiketiyle tutulur.
