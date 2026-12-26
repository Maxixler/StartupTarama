#!/usr/bin/env python3
"""
veritabani.py - SQLite (WAL) Yerel Veritabanı, Kalıcı Oturum/Taslak Hafızası ve
Google Drive / Google One AI Pro (Sheets + Drive + Gemini Flash-Lite) Köprüsü.

Sıfır dış bağımlılık: yalnızca Python 3.10+ standart kütüphanesi (sqlite3, json,
shutil, urllib.request, threading).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import secrets
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DATA = KOK / "data"
DB_YOLU = DATA / "radar_veritabani.sqlite3"
AYARLAR_YOLU = DATA / "yerel_ayarlar.json"

KILIT = threading.RLock()

GOOGLE_APPS_SCRIPT_SABLONU = """// Tüpraş Startup Radar -> Google Sheets & Google Drive Köprüsü
// 1. Google Drive'da yeni bir Google E-Tablosu (Sheets) açın.
// 2. Uzantılar > Apps Script bölümüne bu kodu yapıştırıp kaydedin.
// 3. Dağıt > Yeni dağıtım > Web uygulaması (Erişim: Yalnızca ben veya Bağlantıya sahip herkes).
// 4. Oluşan https://script.google.com/macros/s/.../exec URL'sini Radar > Veritabanı & Drive sekmesine girin.

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var payload = JSON.parse((e.postData && e.postData.contents) || '{}');
    var ss = SpreadsheetApp.getActiveSpreadsheet();

    yazSayfa_(ss, 'Radar_Degerlendirilenler',
      ['Ad', 'Ülke', 'Alan', 'PoC Skor', 'CVC Skor', 'Öneri', 'Karar', 'ATEX', 'Web', 'Güncelleme'],
      (payload.radar || []).map(function(r) {
        return [r.ad, r.ulke, r.alan, r.skor, r.cvc_skor, r.oneri, r.karar_durumu, r.atex, r.web, r.tarama_tarihi];
      })
    );

    yazSayfa_(ss, 'Aday_Havuzu',
      ['Ad', 'Domain', 'Alan', 'Ön Skor', 'Karar', 'Çözüm Tipi', 'PoC Farkı', 'URL'],
      (payload.aday_havuzu || []).map(function(a) {
        return [a.ad, a.domain, a.alan, a.on_skor, a.karar_etiketi, a.cozum_etiketi, a.poc_fark_notu, a.url];
      })
    );

    yazSayfa_(ss, 'Kesif_Oturumlari',
      ['ID', 'Tarih', 'Bağlam', 'Bölge', 'Mod', 'Aday Sayısı', 'Token', 'Süre (ms)'],
      (payload.oturumlar || []).map(function(o) {
        return [o.id, o.olusturma_tarihi, o.baglam, o.bolge_etiketi, o.arama_modu, o.aday_sayisi, o.token_kullanimi, o.sure_ms];
      })
    );

    // 5 TB Google Drive klasörüne JSON anlık yedeği
    var klasorAd = 'Tupras_Startup_Radar_DB';
    var it = DriveApp.getFoldersByName(klasorAd);
    var klasor = it.hasNext() ? it.next() : DriveApp.createFolder(klasorAd);
    var dosyaAd = 'radar_yedek_guncel.json';
    var eski = klasor.getFilesByName(dosyaAd);
    var icerik = JSON.stringify(payload, null, 2);
    if (eski.hasNext()) { eski.next().setContent(icerik); }
    else { klasor.createFile(dosyaAd, icerik, MimeType.PLAIN_TEXT); }

    return ContentService.createTextOutput(JSON.stringify({ ok: true, ts: new Date().toISOString() }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, error: String(err) }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

function yazSayfa_(ss, ad, basliklar, satirlar) {
  var sh = ss.getSheetByName(ad) || ss.insertSheet(ad);
  sh.clearContents();
  sh.appendRow(basliklar);
  if (satirlar && satirlar.length) {
    sh.getRange(2, 1, satirlar.length, basliklar.length).setValues(satirlar);
  }
}
"""

IC_GIZLI_KALIP = [
    r"\btüpraş\w*\b",
    r"\btupras\w*\b",
    r"\bkoç\s+holding\b",
    r"\bkoc\s+holding\b",
    r"\bkoç\b",
    r"\bkoc\b",
    r"\bentek\w*\b",
    r"\baygaz\w*\b",
    r"\bopet\w*\b",
    r"\bizmit\s+rafineri\w*\b",
    r"\bizmir\s+rafineri\w*\b",
    r"\bkırıkkale\s+rafineri\w*\b",
    r"\bkirikkale\s+rafineri\w*\b",
    r"\bbatman\s+rafineri\w*\b",
    r"\baliağa\b",
    r"\baliaga\b",
    r"\bkörfez\b",
    r"\bkorfez\b",
    r"\bkoçdiligence\b",
    r"\bbt\s*port\b",
]


def _simdi() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def _maskele_metin(metin: str) -> str:
    temiz = str(metin or "")
    for kalip in IC_GIZLI_KALIP:
        temiz = re.sub(kalip, "[KURUM]", temiz, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", temiz).strip()


def _sir_maskele(deger: str) -> str:
    s = str(deger or "").strip()
    if not s:
        return ""
    if len(s) <= 8:
        return "••••"
    return f"••••{s[-4:]}"


def _db_hedef(db_yolu: Path | None = None) -> Path:
    p = Path(db_yolu) if db_yolu is not None else DB_YOLU
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _ayar_hedef(ayar_yolu: Path | None = None) -> Path:
    p = Path(ayar_yolu) if ayar_yolu is not None else AYARLAR_YOLU
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _baglan(db_yolu: Path | None = None) -> sqlite3.Connection:
    hedef = _db_hedef(db_yolu)
    conn = sqlite3.connect(str(hedef), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def sema_hazirla(db_yolu: Path | None = None) -> None:
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS kesif_oturumlari (
                    id TEXT PRIMARY KEY,
                    olusturma_tarihi TEXT NOT NULL,
                    baglam TEXT NOT NULL,
                    temiz_baglam TEXT,
                    kategori TEXT,
                    arama_modu TEXT,
                    bolge_kodu TEXT,
                    bolge_etiketi TEXT,
                    aday_sayisi INTEGER DEFAULT 0,
                    canli_ipucu_sayisi INTEGER DEFAULT 0,
                    token_kullanimi INTEGER DEFAULT 0,
                    sure_ms INTEGER DEFAULT 0,
                    sonuc_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_kesif_tarih ON kesif_oturumlari(olusturma_tarihi DESC);

                CREATE TABLE IF NOT EXISTS alt_ajan_loglari (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    oturum_id TEXT NOT NULL,
                    ajan_kodu TEXT,
                    ajan_adi TEXT,
                    gorev TEXT,
                    sorgular_json TEXT,
                    bulunan_sayi INTEGER DEFAULT 0,
                    sure_ms INTEGER DEFAULT 0,
                    token_kullanimi INTEGER DEFAULT 0,
                    durum TEXT,
                    ozet TEXT,
                    FOREIGN KEY (oturum_id) REFERENCES kesif_oturumlari(id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS idx_ajan_oturum ON alt_ajan_loglari(oturum_id);

                CREATE TABLE IF NOT EXISTS studyo_taslaklari (
                    id TEXT PRIMARY KEY,
                    guncelleme_tarihi TEXT NOT NULL,
                    url TEXT,
                    domain TEXT,
                    ad TEXT,
                    lens TEXT,
                    scout_json TEXT,
                    form_json TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_taslak_tarih ON studyo_taslaklari(guncelleme_tarihi DESC);

                CREATE TABLE IF NOT EXISTS startup_kayitlari (
                    anahtar TEXT PRIMARY KEY,
                    kaynak_tablo TEXT NOT NULL,
                    ad TEXT,
                    domain TEXT,
                    ulke TEXT,
                    alan TEXT,
                    asama TEXT,
                    skor REAL,
                    cvc_skor REAL,
                    guncelleme_tarihi TEXT,
                    veri_json TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_startup_kaynak ON startup_kayitlari(kaynak_tablo);

                CREATE TABLE IF NOT EXISTS bulut_senkron_gecmisi (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tarih TEXT NOT NULL,
                    hedef TEXT NOT NULL,
                    durum TEXT NOT NULL,
                    detay TEXT
                );
                """
            )
            conn.commit()
        finally:
            conn.close()


# ---------------------------------------------------------------- Keşif Oturumları
def oturum_kaydet(sonuc_dict: dict, ham_baglam: str = "", db_yolu: Path | None = None) -> str:
    sema_hazirla(db_yolu)
    an = sonuc_dict.get("analiz") or {}
    bolge = sonuc_dict.get("bolge_bilgisi") or {}
    oturum_id = sonuc_dict.get("oturum_id") or (
        "ksf-" + dt.datetime.now().strftime("%Y%m%d%H%M%S") + "-" + secrets.token_hex(2)
    )
    sonuc_dict["oturum_id"] = oturum_id
    tarih = sonuc_dict.get("tarih") or _simdi()
    baglam_val = (ham_baglam or sonuc_dict.get("ham_baglam") or an.get("temiz_baglam") or "").strip()
    temiz_val = (an.get("temiz_baglam") or "").strip()
    adaylar = sonuc_dict.get("adaylar") or []
    canli = sonuc_dict.get("canli_ipuclari") or []
    alt_ajanlar = sonuc_dict.get("alt_ajanlar") or []
    token_say = int(sonuc_dict.get("token_kullanimi") or 0)
    sure_ms = int(sonuc_dict.get("sure_ms") or 0)

    with KILIT:
        conn = _baglan(db_yolu)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO kesif_oturumlari
                (id, olusturma_tarihi, baglam, temiz_baglam, kategori, arama_modu,
                 bolge_kodu, bolge_etiketi, aday_sayisi, canli_ipucu_sayisi,
                 token_kullanimi, sure_ms, sonuc_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    oturum_id,
                    tarih,
                    baglam_val,
                    temiz_val,
                    an.get("kategori_kodu") or "",
                    an.get("etkin_arama_modu") or an.get("arama_modu") or "tumu",
                    bolge.get("kod") or "kuresel",
                    bolge.get("etiket") or "Küresel",
                    len(adaylar),
                    len(canli),
                    token_say,
                    sure_ms,
                    json.dumps(sonuc_dict, ensure_ascii=False),
                ),
            )
            conn.execute("DELETE FROM alt_ajan_loglari WHERE oturum_id = ?", (oturum_id,))
            for aj in alt_ajanlar:
                conn.execute(
                    """
                    INSERT INTO alt_ajan_loglari
                    (oturum_id, ajan_kodu, ajan_adi, gorev, sorgular_json,
                     bulunan_sayi, sure_ms, token_kullanimi, durum, ozet)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        oturum_id,
                        aj.get("kod") or "",
                        aj.get("ad") or "",
                        aj.get("gorev") or "",
                        json.dumps(aj.get("sorgular") or [], ensure_ascii=False),
                        int(aj.get("bulunan") or 0),
                        int(aj.get("sure_ms") or 0),
                        int(aj.get("token") or 0),
                        aj.get("durum") or "tamam",
                        aj.get("ozet") or "",
                    ),
                )
            # Son 100 oturumu tut
            conn.execute(
                """
                DELETE FROM kesif_oturumlari
                WHERE id NOT IN (
                    SELECT id FROM kesif_oturumlari
                    ORDER BY olusturma_tarihi DESC, rowid DESC
                    LIMIT 100
                )
                """
            )
            conn.commit()
        finally:
            conn.close()
    return oturum_id


def oturumlari_listele(limit: int = 25, db_yolu: Path | None = None) -> list[dict]:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            rows = conn.execute(
                """
                SELECT id, olusturma_tarihi, baglam, temiz_baglam, kategori, arama_modu,
                       bolge_kodu, bolge_etiketi, aday_sayisi, canli_ipucu_sayisi,
                       token_kullanimi, sure_ms
                FROM kesif_oturumlari
                ORDER BY olusturma_tarihi DESC, rowid DESC
                LIMIT ?
                """,
                (max(1, min(100, int(limit))),),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()


def oturum_getir(oturum_id: str, db_yolu: Path | None = None) -> dict | None:
    if not oturum_id:
        return None
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            row = conn.execute(
                "SELECT id, baglam, sonuc_json FROM kesif_oturumlari WHERE id = ?",
                (str(oturum_id),),
            ).fetchone()
            if not row:
                return None
            veri = json.loads(row["sonuc_json"])
            veri["oturum_id"] = row["id"]
            veri["ham_baglam"] = row["baglam"]
            return veri
        except Exception:
            return None
        finally:
            conn.close()


def son_oturum_getir(db_yolu: Path | None = None) -> dict | None:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            row = conn.execute(
                """
                SELECT id, baglam, sonuc_json FROM kesif_oturumlari
                ORDER BY olusturma_tarihi DESC, rowid DESC
                LIMIT 1
                """
            ).fetchone()
            if not row:
                return None
            veri = json.loads(row["sonuc_json"])
            veri["oturum_id"] = row["id"]
            veri["ham_baglam"] = row["baglam"]
            return veri
        except Exception:
            return None
        finally:
            conn.close()


def oturum_sil(oturum_id: str, db_yolu: Path | None = None) -> bool:
    if not oturum_id:
        return False
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            cur = conn.execute("DELETE FROM kesif_oturumlari WHERE id = ?", (str(oturum_id),))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()


# ---------------------------------------------------------------- Stüdyo Taslakları
def _temiz_domain(url_or_dom: str) -> str:
    s = str(url_or_dom or "").strip()
    if not s:
        return ""
    u = s if "://" in s else "https://" + s
    try:
        host = urllib.parse.urlparse(u).netloc.lower()
    except Exception:
        return ""
    return host[4:] if host.startswith("www.") else host


def taslak_kaydet(taslak: dict, db_yolu: Path | None = None) -> dict:
    sema_hazirla(db_yolu)
    url = str(taslak.get("url") or "").strip()
    domain = str(taslak.get("domain") or _temiz_domain(url)).strip().lower()
    ad = str(taslak.get("ad") or "").strip()
    lens = "ventures" if taslak.get("lens") == "ventures" else "inovasyon"
    scout_obj = taslak.get("scout")
    form_obj = taslak.get("form")
    ts = _simdi()
    scout_json = json.dumps(scout_obj, ensure_ascii=False) if scout_obj is not None else ""
    form_json = json.dumps(form_obj, ensure_ascii=False) if form_obj is not None else ""

    with KILIT:
        conn = _baglan(db_yolu)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO studyo_taslaklari
                (id, guncelleme_tarihi, url, domain, ad, lens, scout_json, form_json)
                VALUES ('aktif', ?, ?, ?, ?, ?, ?, ?)
                """,
                (ts, url, domain, ad, lens, scout_json, form_json),
            )
            if domain or ad:
                key = f"dom:{domain}" if domain else f"ad:{re.sub(r'[^a-z0-9]+', '-', ad.lower()).strip('-')}"
                conn.execute(
                    """
                    INSERT OR REPLACE INTO studyo_taslaklari
                    (id, guncelleme_tarihi, url, domain, ad, lens, scout_json, form_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (key, ts, url, domain, ad, lens, scout_json, form_json),
                )
            # Son 15 domain/ad taslağını tut (aktif hariç)
            conn.execute(
                """
                DELETE FROM studyo_taslaklari
                WHERE id != 'aktif' AND id NOT IN (
                    SELECT id FROM studyo_taslaklari
                    WHERE id != 'aktif'
                    ORDER BY guncelleme_tarihi DESC
                    LIMIT 15
                )
                """
            )
            conn.commit()
        finally:
            conn.close()
    return {
        "id": "aktif",
        "guncelleme_tarihi": ts,
        "url": url,
        "domain": domain,
        "ad": ad,
        "lens": lens,
    }


def taslak_getir(taslak_id: str = "aktif", db_yolu: Path | None = None) -> dict | None:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            row = conn.execute(
                "SELECT * FROM studyo_taslaklari WHERE id = ?",
                (str(taslak_id or "aktif"),),
            ).fetchone()
            if not row:
                return None
            return {
                "id": row["id"],
                "guncelleme_tarihi": row["guncelleme_tarihi"],
                "url": row["url"] or "",
                "domain": row["domain"] or "",
                "ad": row["ad"] or "",
                "lens": row["lens"] or "inovasyon",
                "scout": json.loads(row["scout_json"]) if row["scout_json"] else None,
                "form": json.loads(row["form_json"]) if row["form_json"] else None,
            }
        except Exception:
            return None
        finally:
            conn.close()


def taslaklari_listele(limit: int = 8, db_yolu: Path | None = None) -> list[dict]:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            rows = conn.execute(
                """
                SELECT id, guncelleme_tarihi, url, domain, ad, lens
                FROM studyo_taslaklari
                WHERE id != 'aktif'
                ORDER BY guncelleme_tarihi DESC
                LIMIT ?
                """,
                (max(1, min(30, int(limit))),),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()


def taslak_sil(taslak_id: str = "aktif", db_yolu: Path | None = None) -> bool:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            cur = conn.execute("DELETE FROM studyo_taslaklari WHERE id = ?", (str(taslak_id or "aktif"),))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()


# ---------------------------------------------------------------- JSON -> SQLite İndeks
def json_kaynaklarindan_senkronla(radar_mod=None, kesif_mod=None, db_yolu: Path | None = None) -> dict:
    sema_hazirla(db_yolu)
    ts = _simdi()
    radar_say = 0
    havuz_say = 0

    with KILIT:
        conn = _baglan(db_yolu)
        try:
            if radar_mod is not None:
                db = radar_mod.db_yukle() or {}
                kayitlar = db.get("kayitlar") or {}
                conn.execute("DELETE FROM startup_kayitlari WHERE kaynak_tablo = 'radar'")
                for slug, r in kayitlar.items():
                    tv = ((r.get("fincept") or {}).get("tupras_ventures")) or {}
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO startup_kayitlari
                        (anahtar, kaynak_tablo, ad, domain, ulke, alan, asama, skor, cvc_skor, guncelleme_tarihi, veri_json)
                        VALUES (?, 'radar', ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            f"radar:{slug}",
                            r.get("ad") or slug,
                            _temiz_domain(r.get("web") or ""),
                            r.get("ulke") or "",
                            r.get("alan") or "",
                            ((r.get("fon") or {}).get("son_tur")) or r.get("tip") or "",
                            float(r.get("skor") or 0),
                            float(tv.get("cvc_skor") or 0),
                            r.get("tarama_tarihi") or ts,
                            json.dumps(r, ensure_ascii=False),
                        ),
                    )
                    radar_say += 1

            if kesif_mod is not None:
                havuz = kesif_mod.havuz_yukle() or {}
                adaylar = havuz.get("adaylar") or {}
                conn.execute("DELETE FROM startup_kayitlari WHERE kaynak_tablo = 'aday_havuzu'")
                for aid, a in adaylar.items():
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO startup_kayitlari
                        (anahtar, kaynak_tablo, ad, domain, ulke, alan, asama, skor, cvc_skor, guncelleme_tarihi, veri_json)
                        VALUES (?, 'aday_havuzu', ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            f"havuz:{aid}",
                            a.get("ad") or aid,
                            _temiz_domain(a.get("url") or aid),
                            a.get("ulke") or "",
                            a.get("alan") or "",
                            a.get("cozum_etiketi") or a.get("karar_etiketi") or "",
                            float(a.get("on_skor") or 0),
                            float(a.get("cvc_skor") or 0),
                            a.get("guncelleme") or a.get("tarih") or ts,
                            json.dumps(a, ensure_ascii=False),
                        ),
                    )
                    havuz_say += 1

            conn.commit()
        finally:
            conn.close()
    return {"radar_say": radar_say, "havuz_say": havuz_say, "tarih": ts}


# ---------------------------------------------------------------- Yerel Ayarlar & Google Drive
def varsayilan_drive_klasoru_bul() -> str:
    ev = Path.home()
    adaylar = [
        Path("G:/Drive'ım"),
        Path("G:/My Drive"),
        ev / "Google Drive",
        ev / "My Drive",
        ev / "GoogleDrive",
    ]
    for k in adaylar:
        try:
            if k.exists() and k.is_dir():
                return str(k / "Tupras_Startup_Radar_DB")
        except Exception:
            continue
    return ""


def _varsayilan_ayarlar() -> dict:
    return {
        "drive_klasoru": "",
        "otomatik_drive_senkron": False,
        "apps_script_webhook_url": "",
        "ic_notlari_maskele": True,
        "gemini_aktif": False,
        "gemini_api_key": "",
        "gemini_model": "gemini-2.5-flash-lite",
    }


def ayarlar_oku(ayar_yolu: Path | None = None) -> dict:
    p = _ayar_hedef(ayar_yolu)
    baz = _varsayilan_ayarlar()
    if not p.exists():
        return baz
    try:
        veri = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(veri, dict):
            baz.update(veri)
    except Exception:
        pass
    return baz


def ayarlar_oku_maskeli(ayar_yolu: Path | None = None) -> dict:
    ham = ayarlar_oku(ayar_yolu)
    key = str(ham.get("gemini_api_key") or "").strip()
    wh = str(ham.get("apps_script_webhook_url") or "").strip()
    return {
        "drive_klasoru": ham.get("drive_klasoru") or "",
        "otomatik_drive_senkron": bool(ham.get("otomatik_drive_senkron", False)),
        "apps_script_webhook_url": _sir_maskele(wh) if wh else "",
        "webhook_var": bool(wh),
        "ic_notlari_maskele": bool(ham.get("ic_notlari_maskele", True)),
        "gemini_aktif": bool(ham.get("gemini_aktif", False)),
        "gemini_api_key": _sir_maskele(key) if key else "",
        "gemini_anahtar_var": bool(key),
        "gemini_model": ham.get("gemini_model") or "gemini-2.5-flash-lite",
    }


def webhook_guvenli_mi(url: str) -> bool:
    u = str(url or "").strip()
    if not u:
        return True
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    if host == "script.google.com" and parsed.path.startswith("/macros/s/"):
        return True
    if host == "script.googleusercontent.com":
        return True
    return False


def ayarlar_kaydet(yeni: dict, ayar_yolu: Path | None = None) -> dict:
    with KILIT:
        mevcut = ayarlar_oku(ayar_yolu)
        if "drive_klasoru" in yeni:
            mevcut["drive_klasoru"] = str(yeni.get("drive_klasoru") or "").strip()
        if "otomatik_drive_senkron" in yeni:
            mevcut["otomatik_drive_senkron"] = bool(yeni.get("otomatik_drive_senkron"))
        if "ic_notlari_maskele" in yeni:
            mevcut["ic_notlari_maskele"] = bool(yeni.get("ic_notlari_maskele"))
        if "gemini_aktif" in yeni:
            mevcut["gemini_aktif"] = bool(yeni.get("gemini_aktif"))
        if "gemini_model" in yeni:
            m = str(yeni.get("gemini_model") or "gemini-2.5-flash-lite").strip()
            if m in ("gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"):
                mevcut["gemini_model"] = m

        if "gemini_api_key" in yeni:
            gv = str(yeni.get("gemini_api_key") or "").strip()
            if gv.upper() == "SIL":
                mevcut["gemini_api_key"] = ""
            elif gv and not gv.startswith("••••"):
                mevcut["gemini_api_key"] = gv
            elif gv == "":
                mevcut["gemini_api_key"] = ""

        if "apps_script_webhook_url" in yeni:
            wv = str(yeni.get("apps_script_webhook_url") or "").strip()
            if wv.upper() == "SIL":
                mevcut["apps_script_webhook_url"] = ""
            elif wv and not wv.startswith("••••"):
                if not webhook_guvenli_mi(wv):
                    raise ValueError(
                        "Webhook URL yalnızca https://script.google.com/macros/s/... veya script.googleusercontent.com olabilir."
                    )
                mevcut["apps_script_webhook_url"] = wv
            elif wv == "":
                mevcut["apps_script_webhook_url"] = ""

        p = _ayar_hedef(ayar_yolu)
        gecici = p.with_suffix(".json.tmp")
        gecici.write_text(json.dumps(mevcut, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(gecici, p)
    return ayarlar_oku_maskeli(ayar_yolu)


def _senkron_kayit(hedef: str, durum: str, detay: str, db_yolu: Path | None = None) -> None:
    sema_hazirla(db_yolu)
    with KILIT:
        conn = _baglan(db_yolu)
        try:
            conn.execute(
                "INSERT INTO bulut_senkron_gecmisi (tarih, hedef, durum, detay) VALUES (?, ?, ?, ?)",
                (_simdi(), hedef, durum, detay[:500]),
            )
            conn.execute(
                """
                DELETE FROM bulut_senkron_gecmisi
                WHERE id NOT IN (SELECT id FROM bulut_senkron_gecmisi ORDER BY id DESC LIMIT 40)
                """
            )
            conn.commit()
        finally:
            conn.close()


def _atomik_json_yaz(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def bulut_senkronla(
    radar_mod=None,
    kesif_mod=None,
    hedef: str = "tumu",
    db_yolu: Path | None = None,
    ayar_yolu: Path | None = None,
    ozel_drive_klasoru: str | None = None,
) -> dict:
    """
    1) Yerel JSON kayıtlarını SQLite'a indeksler.
    2) Drive masaüstü klasörü tanımlıysa (veya ozel_drive_klasoru verildiyse) sqlite3.backup() + JSON yedeklerini yazar.
    3) Apps Script webhook tanımlıysa Google Sheets + Google Drive'a HTTPS POST ile aktarır.
    """
    indeks = json_kaynaklarindan_senkronla(radar_mod, kesif_mod, db_yolu=db_yolu)
    ayarlar = ayarlar_oku(ayar_yolu)
    maskele = bool(ayarlar.get("ic_notlari_maskele", True))

    radar_ozet = []
    if radar_mod is not None:
        kayitlar = (radar_mod.db_yukle() or {}).get("kayitlar") or {}
        for slug, r in kayitlar.items():
            tv = ((r.get("fincept") or {}).get("tupras_ventures")) or {}
            not_txt = _maskele_metin(r.get("notlar") or "") if maskele else (r.get("notlar") or "")
            uc_list = r.get("tupras_use_case") or []
            if maskele:
                uc_list = [_maskele_metin(u) for u in uc_list]
            radar_ozet.append(
                {
                    "slug": slug,
                    "ad": r.get("ad") or slug,
                    "ulke": r.get("ulke") or "",
                    "alan": r.get("alan") or "",
                    "skor": r.get("skor") or 0,
                    "cvc_skor": tv.get("cvc_skor") or 0,
                    "oneri": r.get("oneri") or "",
                    "karar_durumu": r.get("karar_durumu") or "",
                    "atex": ((r.get("saha") or {}).get("atex_iecex")) or "",
                    "web": r.get("web") or "",
                    "tarama_tarihi": r.get("tarama_tarihi") or "",
                    "use_case": uc_list,
                    "notlar": not_txt,
                }
            )

    havuz_ozet = []
    if kesif_mod is not None:
        for aid, a in ((kesif_mod.havuz_yukle() or {}).get("adaylar") or {}).items():
            havuz_ozet.append(
                {
                    "id": aid,
                    "ad": a.get("ad") or aid,
                    "domain": _temiz_domain(a.get("url") or aid),
                    "alan": a.get("alan") or "",
                    "on_skor": a.get("on_skor") or 0,
                    "karar_etiketi": a.get("karar_etiketi") or "",
                    "cozum_etiketi": a.get("cozum_etiketi") or "",
                    "poc_fark_notu": _maskele_metin(a.get("poc_fark_notu") or "") if maskele else (a.get("poc_fark_notu") or ""),
                    "url": a.get("url") or "",
                }
            )

    oturumlar_ozet = oturumlari_listele(25, db_yolu=db_yolu)
    sonuclar: dict = {"indeks": indeks, "hedefler": {}}

    # 1) Google Drive Masaüstü Klasörü
    drive_hedef = (ozel_drive_klasoru if ozel_drive_klasoru is not None else (ayarlar.get("drive_klasoru") or "")).strip()
    if hedef in ("tumu", "drive") and drive_hedef:
        try:
            hd = Path(drive_hedef)
            hd.mkdir(parents=True, exist_ok=True)
            kaynak_db = _db_hedef(db_yolu)
            yedek_db = hd / "radar_veritabani.sqlite3"
            gecici_db = hd / "radar_veritabani.sqlite3.tmp"
            with KILIT:
                src_c = _baglan(kaynak_db)
                dst_c = sqlite3.connect(str(gecici_db))
                try:
                    src_c.backup(dst_c)
                finally:
                    dst_c.close()
                    src_c.close()
                os.replace(gecici_db, yedek_db)
            _atomik_json_yaz(hd / "radar_degerlendirilenler.json", radar_ozet)
            _atomik_json_yaz(hd / "aday_havuzu.json", havuz_ozet)
            _atomik_json_yaz(hd / "kesif_oturumlari.json", oturumlar_ozet)
            detay = f"{len(radar_ozet)} radar, {len(havuz_ozet)} havuz, {len(oturumlar_ozet)} oturum → {hd}"
            _senkron_kayit("google_drive_klasor", "tamam", detay, db_yolu=db_yolu)
            sonuclar["hedefler"]["drive_klasor"] = {"ok": True, "yol": str(hd), "detay": detay}
        except Exception as e:
            _senkron_kayit("google_drive_klasor", "hata", str(e), db_yolu=db_yolu)
            sonuclar["hedefler"]["drive_klasor"] = {"ok": False, "error": str(e)}

    # 2) Google One AI Pro (Sheets + Drive) Apps Script Webhook
    wh_url = str(ayarlar.get("apps_script_webhook_url") or "").strip()
    if hedef in ("tumu", "sheets", "webhook") and wh_url:
        if not webhook_guvenli_mi(wh_url):
            msg = "Webhook URL güvenlik kontrolünden geçemedi."
            _senkron_kayit("google_sheets_webhook", "hata", msg, db_yolu=db_yolu)
            sonuclar["hedefler"]["google_sheets"] = {"ok": False, "error": msg}
        else:
            try:
                paket = {
                    "guncelleme": _simdi(),
                    "maskelendi": maskele,
                    "radar": radar_ozet,
                    "aday_havuzu": havuz_ozet,
                    "oturumlar": oturumlar_ozet,
                }
                raw = json.dumps(paket, ensure_ascii=False).encode("utf-8")
                req = urllib.request.Request(
                    wh_url,
                    data=raw,
                    method="POST",
                    headers={"Content-Type": "application/json; charset=utf-8"},
                )
                with urllib.request.urlopen(req, timeout=12) as resp:
                    yanit_txt = resp.read(2000).decode("utf-8", errors="replace")
                detay = f"HTTP {resp.status}: {len(radar_ozet)} radar, {len(havuz_ozet)} havuz, {len(oturumlar_ozet)} oturum gönderildi."
                _senkron_kayit("google_sheets_webhook", "tamam", detay, db_yolu=db_yolu)
                sonuclar["hedefler"]["google_sheets"] = {"ok": True, "detay": detay, "yanit": yanit_txt[:200]}
            except Exception as e:
                _senkron_kayit("google_sheets_webhook", "hata", str(e), db_yolu=db_yolu)
                sonuclar["hedefler"]["google_sheets"] = {"ok": False, "error": str(e)}

    if not sonuclar["hedefler"]:
        detay = f"Yerel SQLite güncellendi ({indeks['radar_say']} radar, {indeks['havuz_say']} havuz)."
        _senkron_kayit("yerel_sqlite", "tamam", detay, db_yolu=db_yolu)
        sonuclar["hedefler"]["yerel_sqlite"] = {"ok": True, "detay": detay}

    sonuclar["ok"] = all(v.get("ok") for v in sonuclar["hedefler"].values())
    return sonuclar


def db_durum_ozeti(
    radar_mod=None,
    kesif_mod=None,
    db_yolu: Path | None = None,
    ayar_yolu: Path | None = None,
) -> dict:
    sema_hazirla(db_yolu)
    if radar_mod is not None or kesif_mod is not None:
        try:
            json_kaynaklarindan_senkronla(radar_mod, kesif_mod, db_yolu=db_yolu)
        except Exception:
            pass
    hedef = _db_hedef(db_yolu)
    boyut_kb = round(hedef.stat().st_size / 1024.0, 1) if hedef.exists() else 0.0

    with KILIT:
        conn = _baglan(db_yolu)
        try:
            def _cnt(tbl: str, kosul: str = "") -> int:
                q = f"SELECT COUNT(*) FROM {tbl}" + (f" WHERE {kosul}" if kosul else "")
                return int(conn.execute(q).fetchone()[0])

            sayilar = {
                "radar": _cnt("startup_kayitlari", "kaynak_tablo = 'radar'"),
                "aday_havuzu": _cnt("startup_kayitlari", "kaynak_tablo = 'aday_havuzu'"),
                "kesif_oturumlari": _cnt("kesif_oturumlari"),
                "alt_ajan_loglari": _cnt("alt_ajan_loglari"),
                "studyo_taslaklari": _cnt("studyo_taslaklari"),
            }
            gecmis = [
                dict(r)
                for r in conn.execute(
                    "SELECT tarih, hedef, durum, detay FROM bulut_senkron_gecmisi ORDER BY id DESC LIMIT 10"
                ).fetchall()
            ]
        finally:
            conn.close()

    return {
        "db_yolu": str(hedef),
        "db_boyut_kb": boyut_kb,
        "sayilar": sayilar,
        "senkron_gecmisi": gecmis,
        "ayarlar": ayarlar_oku_maskeli(ayar_yolu),
        "onerilen_drive_klasoru": varsayilan_drive_klasoru_bul(),
        "apps_script_sablonu": GOOGLE_APPS_SCRIPT_SABLONU,
    }
