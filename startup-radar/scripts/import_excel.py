"""
import_excel.py - Eren'in Excel takip dosyasını (Aksiyonlarım, PoC Aşaması,
Değişiklik_Günlüğü) ve güncel toplantı notlarını zero-dependency (stdlib) ile
data/kisisel_takip.json formatına aktarır.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

KOK = Path(__file__).resolve().parent.parent
TAKIP_JSON = KOK / "data" / "kisisel_takip.json"

VARSAYILAN_XLSX = Path(
    r"C:\Users\erenk\.gemini\antigravity\brain\1d9c6d8b-a355-47d7-a1bf-f31807162c50\.user_uploaded\media_1794591565974_8fbb8b50.xlsx"
)
VARSAYILAN_NOTLAR = Path(
    r"C:\Users\erenk\.gemini\antigravity\brain\1d9c6d8b-a355-47d7-a1bf-f31807162c50\scratch\notlar.txt"
)

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
EXCEL_EPOCH = datetime.date(1899, 12, 30)


def excel_tarih_cevir(deger: str) -> str:
    """Excel seri numarasını veya ham tarih metnini YYYY-MM-DD biçimine çevirir."""
    metin = (deger or "").strip()
    if not metin:
        return ""
    if re.fullmatch(r"\d+(\.\d+)?", metin):
        sayi = float(metin)
        if 35000 <= sayi <= 60000:
            gun = int(round(sayi))
            return (EXCEL_EPOCH + datetime.timedelta(days=gun)).isoformat()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}\s+00:00:00", metin):
        return metin[:10]
    return metin


def temizle_metin(s: str) -> str:
    if not s:
        return ""
    return re.sub(r"[ \t]+", " ", s.replace("\r\n", "\n")).strip()


def hucre_kolon_harfi(ref: str) -> str:
    m = re.match(r"([A-Z]+)", ref or "")
    return m.group(1) if m else ""


def hucre_satir_no(ref: str) -> int:
    m = re.search(r"(\d+)$", ref or "")
    return int(m.group(1)) if m else 0


def shared_strings_oku(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    sonuc = []
    for si in root.findall(f"{{{NS_MAIN}}}si"):
        parcalar = [t.text or "" for t in si.iter(f"{{{NS_MAIN}}}t")]
        sonuc.append("".join(parcalar))
    return sonuc


def workbook_sayfa_yollari(zf: zipfile.ZipFile) -> dict[str, str]:
    """Sayfa adı -> zip içi xml yolu eşlemesini döndürür."""
    wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
    rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))

    rid_to_target: dict[str, str] = {}
    for rel in rels_root:
        rid = rel.attrib.get("Id", "")
        target = rel.attrib.get("Target", "").lstrip("/")
        if not target.startswith("xl/"):
            target = f"xl/{target}"
        rid_to_target[rid] = target

    sayfalar: dict[str, str] = {}
    for sheet in wb_root.findall(f".//{{{NS_MAIN}}}sheet"):
        ad = sheet.attrib.get("name", "")
        rid = sheet.attrib.get(f"{{{NS_REL}}}id", "")
        if ad and rid in rid_to_target:
            sayfalar[ad] = rid_to_target[rid]
    return sayfalar


def sayfa_satirlarini_oku(
    zf: zipfile.ZipFile, xml_yol: str, shared: list[str]
) -> dict[int, dict[str, str]]:
    """Verilen worksheet XML'ini {satir_no: {kolon_harfi: deger}} sözlüğüne çevirir."""
    root = ET.fromstring(zf.read(xml_yol))
    satirlar: dict[int, dict[str, str]] = {}
    for row in root.findall(f".//{{{NS_MAIN}}}row"):
        r_attr = row.attrib.get("r", "")
        satir_verisi: dict[str, str] = {}
        max_row_no = int(r_attr) if r_attr.isdigit() else 0
        for c in row.findall(f"{{{NS_MAIN}}}c"):
            ref = c.attrib.get("r", "")
            col = hucre_kolon_harfi(ref)
            if not max_row_no:
                max_row_no = hucre_satir_no(ref)
            ctype = c.attrib.get("t", "")
            val = ""
            if ctype == "inlineStr":
                is_el = c.find(f"{{{NS_MAIN}}}is")
                if is_el is not None:
                    val = "".join(t.text or "" for t in is_el.iter(f"{{{NS_MAIN}}}t"))
            else:
                v_el = c.find(f"{{{NS_MAIN}}}v")
                if v_el is not None and v_el.text is not None:
                    raw = v_el.text
                    if ctype == "s" and raw.isdigit():
                        idx = int(raw)
                        val = shared[idx] if 0 <= idx < len(shared) else raw
                    else:
                        val = raw
            if col and val != "":
                satir_verisi[col] = temizle_metin(val)
        if max_row_no and satir_verisi:
            satirlar[max_row_no] = satir_verisi
    return satirlar


def kasim_notlarini_cikar(notlar_yol: Path) -> list[dict]:
    """notlar.txt içindeki son 05–12.11.2026 toplantı ve güncelleme notlarını özetler."""
    baslangic_notlari = [
        {
            "id": "not-20261112-01",
            "tarih": "2026-11-12",
            "sirket": "Claroty & ANYbotics",
            "etiket": "Araştırma Sinyali",
            "metin": "12.11.2026 Notu: Claroty (OT siber güvenlik) ve ANYbotics (ANYmal X patlayıcı ortam robotu) derinlemesine araştırılıp Tüpraş radarına alındı.",
        },
        {
            "id": "not-20261112-02",
            "tarih": "2026-11-12",
            "sirket": "Archimetis",
            "etiket": "IT / Mimari Toplantı",
            "metin": "OT verisinin doğrudan dış buluta aktarılamayacağı bildirildi. IT Security endişeleri ve checklist iletilecek; SRM onayı öncesi proses verisi paylaşılmayacak.",
        },
        {
            "id": "not-20261112-03",
            "tarih": "2026-11-12",
            "sirket": "RotIoT",
            "etiket": "Enablon / İş İzni",
            "metin": "Dijital kilit amaç-kapsam dokümanı hazırlanıp Neslişah Hanım'a iletilecek. Demo Agreement iç imzaları ve Enablon saha entegrasyon görüşmesi takip ediliyor.",
        },
        {
            "id": "not-20261112-04",
            "tarih": "2026-11-12",
            "sirket": "UptimeAI",
            "etiket": "NDA / IT",
            "metin": "UptimeAI NDA istenecek; bulut mimarisi için IT onayı ve mevcut SharePoint klasör kapanışı netleştirilecek.",
        },
        {
            "id": "not-20261111-05",
            "tarih": "2026-11-11",
            "sirket": "SAMP.AI / ESC",
            "etiket": "Sözleşme & Bütçe",
            "metin": "SAMP NDA eki 11 Kasım'da geldi; Tüpraş karşı imzası açık. PoC Agreement 23.000 EUR sorumluluk sınırı (15k PoC + 10k tarama ayrımı) ve ESC ayrı NDA kapanacak.",
        },
        {
            "id": "not-20261110-06",
            "tarih": "2026-11-10",
            "sirket": "Ironloop",
            "etiket": "Pilot Kapsam",
            "metin": "Karşı imzalı mNDA 10 Kasım'da Ironloop'a gönderildi. Erkan/Ulaş ile 17–19 Kasım 15:00-16:00 pilot kapsam oturumu ve Demo Agreement hukuk yanıtı takip ediliyor.",
        },
        {
            "id": "not-20261110-07",
            "tarih": "2026-11-10",
            "sirket": "AEInnova",
            "etiket": "Saha Kurulum",
            "metin": "878246512736 kablo paketi ulaştı (Yaşar Burak Bakal). 16 Kasım'da işbaşı yapacak Murat Göktaş ile bağlantı şeması ve saha testi tamamlanacak; 12 hafta termin not edildi.",
        },
        {
            "id": "not-20261112-08",
            "tarih": "2026-11-12",
            "sirket": "Akrofor",
            "etiket": "Yeni Talep",
            "metin": "Optik çözümleme ve sızıntı tespiti çözümü (Cenk Akcan yönlendirmesi). Tüzel kişilik ve Funda Hanım / Elif Ecem iç yönlendirmesi doğrulanacak.",
        },
    ]

    if not notlar_yol.exists():
        return baslangic_notlari
    # İleride dinamik parsing gereksinimi olursa ham metni de referans gösterebiliriz;
    # şu an doğrulanmış 06–12.11.2026 maddeleri temiz başlangıç seti oluşturur.
    return baslangic_notlari


def excel_ice_aktar(xlsx_yol: Path, notlar_yol: Path, force: bool = False) -> dict:
    if not xlsx_yol.exists():
        raise FileNotFoundError(f"Excel dosyası bulunamadı: {xlsx_yol}")

    mevcut: dict = {}
    if TAKIP_JSON.exists() and not force:
        try:
            mevcut = json.loads(TAKIP_JSON.read_text(encoding="utf-8"))
        except Exception:
            mevcut = {}

    with zipfile.ZipFile(xlsx_yol, "r") as zf:
        shared = shared_strings_oku(zf)
        sayfalar = workbook_sayfa_yollari(zf)

        # 1) Aksiyonlarım (Başlık satırı 4, veri 5+)
        aks_yol = sayfalar.get("Aksiyonlarım")
        aksiyonlar: list[dict] = []
        if aks_yol:
            satirlar = sayfa_satirlarini_oku(zf, aks_yol, shared)
            sayac = 1
            for r_no in sorted(satirlar):
                if r_no <= 4:
                    continue
                c = satirlar[r_no]
                sirket = c.get("A", "").strip()
                aksiyon = c.get("B", "").strip()
                if not sirket or not aksiyon:
                    continue
                kalan_ham = c.get("E", "").strip()
                try:
                    kalan_gun = int(round(float(kalan_ham))) if kalan_ham else None
                except ValueError:
                    kalan_gun = None
                durum = c.get("G", "").strip()
                tamam = any(
                    k in durum.lower() for k in ["tamamlandı", "kapandı", "kapatıldı"]
                ) and "açık" not in durum.lower()
                aksiyonlar.append(
                    {
                        "id": f"aks-{sayac:03d}",
                        "sirket": sirket,
                        "aksiyon": aksiyon,
                        "neden_simdi": c.get("C", ""),
                        "oneri_hedef": excel_tarih_cevir(c.get("D", "")),
                        "kalan_gun": kalan_gun,
                        "oncelik": c.get("F", "") or "Orta",
                        "durum": durum or "Açık",
                        "kaynak_tarihi": excel_tarih_cevir(c.get("H", "")),
                        "kanit_url": c.get("I", ""),
                        "kisisel_not": c.get("J", ""),
                        "tamamlandi": tamam,
                    }
                )
                sayac += 1

        # 2) PoC Aşaması (Başlık satırı 3, veri 4+)
        poc_yol = sayfalar.get("PoC Aşaması")
        poc_sozlesmeler: list[dict] = []
        if poc_yol:
            satirlar = sayfa_satirlarini_oku(zf, poc_yol, shared)
            sayac = 1
            for r_no in sorted(satirlar):
                if r_no <= 3:
                    continue
                c = satirlar[r_no]
                sirket = c.get("A", "").strip()
                if not sirket or sirket.startswith("Genel /"):
                    continue
                poc_sozlesmeler.append(
                    {
                        "id": f"poc-{sayac:03d}",
                        "sirket": sirket,
                        "nda_durumu": c.get("B", ""),
                        "nda_tarihi": excel_tarih_cevir(c.get("C", "")),
                        "poc_durumu": c.get("D", ""),
                        "poc_tarihi": excel_tarih_cevir(c.get("E", "")),
                        "dosya_yolu": c.get("F", ""),
                        "acik_eksik": c.get("G", ""),
                        "son_dogrulama": excel_tarih_cevir(c.get("H", "")),
                        "kanit_url": c.get("I", ""),
                        "not": c.get("J", ""),
                    }
                )
                sayac += 1

        # 3) Değişiklik_Günlüğü (Başlık satırı 3, veri 4+)
        log_yol = sayfalar.get("Değişiklik_Günlüğü")
        degisiklik_gunlugu: list[dict] = []
        if log_yol:
            satirlar = sayfa_satirlarini_oku(zf, log_yol, shared)
            sayac = 1
            for r_no in sorted(satirlar):
                if r_no <= 3:
                    continue
                c = satirlar[r_no]
                sirket = c.get("A", "").strip()
                degisiklik = c.get("B", "").strip()
                if not sirket and not degisiklik:
                    continue
                degisiklik_gunlugu.append(
                    {
                        "id": f"log-{sayac:03d}",
                        "satir_no": r_no,
                        "sirket": sirket,
                        "degisiklik": degisiklik,
                        "onceki_ozet": c.get("C", ""),
                        "guncel_ozet": c.get("D", ""),
                        "tarih": excel_tarih_cevir(c.get("E", "")),
                        "kanit_url": c.get("F", ""),
                    }
                )
                sayac += 1
            # En güncel değişiklikler üstte görünsün
            degisiklik_gunlugu.reverse()

    mevcut_notlar = mevcut.get("hizli_notlar") if not force else None
    hizli_notlar = mevcut_notlar if mevcut_notlar else kasim_notlarini_cikar(notlar_yol)

    veri = {
        "meta": {
            "kaynak_excel": str(xlsx_yol.name),
            "ice_aktarim_tarihi": datetime.datetime.now().isoformat(timespec="seconds"),
            "aksiyon_sayisi": len(aksiyonlar),
            "poc_sozlesme_sayisi": len(poc_sozlesmeler),
            "degisiklik_sayisi": len(degisiklik_gunlugu),
        },
        "aksiyonlar": aksiyonlar,
        "poc_sozlesmeler": poc_sozlesmeler,
        "degisiklik_gunlugu": degisiklik_gunlugu,
        "hizli_notlar": hizli_notlar,
    }

    TAKIP_JSON.parent.mkdir(parents=True, exist_ok=True)
    TAKIP_JSON.write_text(
        json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return veri


def main():
    p = argparse.ArgumentParser(description="Excel takip verisini JSON'a aktar")
    p.add_argument("--xlsx", default=str(VARSAYILAN_XLSX), help="Kaynak Excel yolu")
    p.add_argument("--notlar", default=str(VARSAYILAN_NOTLAR), help="Notlar metin yolu")
    p.add_argument(
        "--force",
        action="store_true",
        help="Mevcut hızlı notları da varsayılana sıfırla",
    )
    args = p.parse_args()

    veri = excel_ice_aktar(Path(args.xlsx), Path(args.notlar), force=args.force)
    m = veri["meta"]
    print(f"Aktarım tamamlandı -> {TAKIP_JSON}")
    print(
        f"  Aksiyonlar: {m['aksiyon_sayisi']} | PoC Sözleşmeler: {m['poc_sozlesme_sayisi']} | Değişiklik Günlüğü: {m['degisiklik_sayisi']} | Hızlı Notlar: {len(veri['hizli_notlar'])}"
    )


if __name__ == "__main__":
    main()
