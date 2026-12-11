#!/usr/bin/env python3
"""
export_demo.py - Tüpraş Startup Radar panelinin o anki halini, sunucu/Python gerektirmeden
çift tıklayarak açılabilen salt okunur bir klasöre (ve ZIP'e) aktarır.

Kullanım:
  python scripts/export_demo.py                 -> startup-radar/demo_paylasim/ ve .zip
  python scripts/export_demo.py --out D:\\Demo   -> istenen klasöre

Üretilen klasörde `index.html` dosyasına çift tıklamak yeterlidir.
Canlı veriler (radar, atlas, havuz, takip, one-pager) demo_data.js içine gömülür;
kaydetme / canlı tarama gibi yazma işlemleri demo sürümde kapalıdır.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
import threading
import urllib.parse
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
KOK = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import atlas_intel  # noqa: E402
import radar  # noqa: E402
import web_app  # noqa: E402

WEB = KOK / "web"
SAYFALAR = ["index.html", "kesif.html", "radar.html", "atlas.html", "takip.html"]

SHIM_JS = r"""/* Demo (salt okunur) ağ katmanı: /api/* GET isteklerini gömülü anlık görüntüden yanıtlar. */
(function () {
  const DATA = window.__DEMO_DATA || {};
  const realFetch = window.fetch ? window.fetch.bind(window) : null;
  const json = (obj, status) => new Response(JSON.stringify(obj), { status: status || 200, headers: { "Content-Type": "application/json" } });
  window.__DEMO_MODE__ = true;

  window.fetch = function (input, opts) {
    const raw = typeof input === "string" ? input : (input && input.url) || "";
    const method = ((opts && opts.method) || "GET").toUpperCase();
    if (raw.indexOf("/api/") === -1) return realFetch ? realFetch(input, opts) : Promise.reject(new Error("offline"));
    const u = new URL(raw, "http://demo.local");
    const p = u.pathname;
    if (method !== "GET") {
      return Promise.resolve(json({ ok: false, error: "Demo (salt okunur) sürümde bu işlem kapalı. Canlı sürümde kullanılabilir." }, 403));
    }
    if (p === "/api/state") return Promise.resolve(json(DATA.state));
    if (p === "/api/radar") return Promise.resolve(json(DATA.radar));
    if (p === "/api/takip") return Promise.resolve(json(DATA.takip));
    if (p === "/api/kesif/havuz") return Promise.resolve(json(DATA.havuz));
    if (p === "/api/atlas") {
      const prof = u.searchParams.get("profile") === "public" ? "public" : "team";
      return Promise.resolve(json(DATA.atlas[prof]));
    }
    if (p.indexOf("/api/onepager/") === 0) {
      const slug = decodeURIComponent(p.slice("/api/onepager/".length));
      return Promise.resolve(json(DATA.onepager[slug] || { ok: true, slug: slug, onepager_md: "", osint_md: "" }));
    }
    if (p.indexOf("/api/kesif/aday/") === 0) {
      const id = decodeURIComponent(p.split("/").pop());
      const s = (DATA.aday || {})[id];
      return Promise.resolve(s ? json({ ok: true, scout: s }) : json({ ok: false, error: "Demo anlık görüntüsünde bu aday yok." }, 404));
    }
    return Promise.resolve(json({ ok: false, error: "Demo sürümde kullanılamaz: " + p }, 404));
  };

  document.addEventListener("DOMContentLoaded", function () {
    const bar = document.createElement("div");
    bar.setAttribute("role", "status");
    bar.style.cssText = "position:sticky;top:0;z-index:9999;padding:6px 12px;text-align:center;font:500 12.5px system-ui,sans-serif;background:#3a2f0b;color:#ffe9a6;border-bottom:1px solid #8a6d12";
    bar.textContent = "Demo anlık görüntüsü · " + (DATA.meta && DATA.meta.tarih || "") + " · salt okunur: kaydetme, canlı tarama ve yeni analiz bu sürümde kapalıdır.";
    document.body.insertBefore(bar, document.body.firstChild);
  });
})();
"""


def _sunucu_baslat():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), web_app.RadarHandler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def _get(base: str, yol: str):
    with urllib.request.urlopen(base + yol, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def _get_bytes(base: str, yol: str) -> bytes:
    with urllib.request.urlopen(base + yol, timeout=60) as r:
        return r.read()


def _yollari_goreceli_yap(metin: str, js: bool = False) -> str:
    # Statik HTML/JS bağlantıları: "/" ve "/x.html" -> göreli; /api/ bağlantıları ayrı ele alınır.
    metin = metin.replace('href="/api/download/csv', 'href="radar_export.csv')
    metin = metin.replace('href="/api/atlas/export?profile=team"', 'href="atlas_radar_team.html"')
    metin = metin.replace('href="/api/atlas/export?profile=public"', 'href="atlas_radar_public.html"')
    metin = metin.replace("/api/download/csv?slugs=", "radar_export.csv?slugs=")
    metin = metin.replace('"/api/download/csv"', '"radar_export.csv"')
    metin = metin.replace('href: "/api/download/csv"', 'href: "radar_export.csv"')
    metin = re.sub(r'(href|src)="/\?', r'\1="index.html?', metin)
    metin = re.sub(r'(href|src)="/"', r'\1="index.html"', metin)
    metin = re.sub(r'(href|src)="/(?!api/)([A-Za-z0-9_\-]+\.(?:html|css|js))', r'\1="\2', metin)
    metin = re.sub(r'href:\s*"/(?!api/)([A-Za-z0-9_\-]+\.(?:html))', r'href: "\1', metin)
    metin = re.sub(r'(window\.location\.href\s*=\s*[`"\'])/(?!api/)([A-Za-z0-9_\-]*\.html)', r'\1\2', metin)
    metin = re.sub(r'(window\.location\.href\s*=\s*[`"\'])/\?', r'\1index.html?', metin)
    metin = re.sub(r'(href:\s*)"/"', r'\1"index.html"', metin)
    metin = re.sub(r'([`"\'])/\?(url|load|havuz|highlight|ad)=', r'\1index.html?\2=', metin)
    metin = re.sub(r'([`"\'])/((?:index|kesif|radar|atlas|takip)\.html)', r'\1\2', metin)
    return metin


def disa_aktar(out: Path, zip_yaz: bool = True) -> dict:
    srv, base = _sunucu_baslat()
    try:
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)

        # 1) Veri anlık görüntüsü
        state = _get(base, "/api/state")
        radar_j = _get(base, "/api/radar")
        takip = _get(base, "/api/takip")
        havuz = _get(base, "/api/kesif/havuz")
        atlas = {p: _get(base, f"/api/atlas?profile={p}") for p in ("team", "public")}

        slugs = list((state.get("radar") or {}).keys())
        onepager = {s: _get(base, "/api/onepager/" + urllib.parse.quote(s)) for s in slugs}

        aday = {}
        for a in havuz.get("adaylar", []):
            if a.get("durum") != "tamam":
                continue
            try:
                aday[a["id"]] = _get(base, "/api/kesif/aday/" + urllib.parse.quote(a["id"]))["scout"]
            except Exception:
                continue

        csv_bytes = _get_bytes(base, "/api/download/csv")
        (out / "radar_export.csv").write_bytes(csv_bytes)

        data = {
            "meta": {"tarih": dt.datetime.now().strftime("%d.%m.%Y %H:%M"), "radar": len(slugs)},
            "state": state,
            "radar": radar_j,
            "takip": takip,
            "havuz": havuz,
            "atlas": atlas,
            "onepager": onepager,
            "aday": aday,
        }
        blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        (out / "demo_data.js").write_text("window.__DEMO_DATA = " + blob + ";\n", encoding="utf-8")
        (out / "demo_shim.js").write_text(SHIM_JS, encoding="utf-8")

        # 2) Atlas bağımsız HTML dosyaları
        for prof in ("team", "public"):
            (out / f"atlas_radar_{prof}.html").write_text(atlas_intel.export_standalone_html(prof), encoding="utf-8")

        # 3) Statik sayfalar
        for ad in SAYFALAR:
            h = (WEB / ad).read_text(encoding="utf-8")
            h = _yollari_goreceli_yap(h)
            h = h.replace("<head>", '<head>\n<script src="demo_data.js"></script>\n<script src="demo_shim.js"></script>', 1)
            (out / ad).write_text(h, encoding="utf-8")
        shutil.copy2(WEB / "styles.css", out / "styles.css")
        cj = _yollari_goreceli_yap((WEB / "common.js").read_text(encoding="utf-8"), js=True)
        (out / "common.js").write_text(cj, encoding="utf-8")

        (out / "OKU.txt").write_text(
            "Tüpraş Startup Radar - Demo (salt okunur anlık görüntü)\n"
            f"Oluşturulma: {data['meta']['tarih']}\n\n"
            "Açmak için: index.html dosyasına çift tıklayın (Chrome / Edge önerilir).\n"
            "İnternet gerekmez; yalnızca yazı tipleri çevrimiçiyken daha güzel görünür.\n"
            "Kaydetme, canlı tarama ve yeni startup analizi bu sürümde kapalıdır.\n"
            "İç kullanım içindir; Atlas 'Ekip İçi' profili lisanslı veri içerir, dışarı göndermeyin.\n",
            encoding="utf-8",
        )

        zip_yolu = None
        if zip_yaz:
            zip_yolu = out.with_suffix(".zip")
            if zip_yolu.exists():
                zip_yolu.unlink()
            with zipfile.ZipFile(zip_yolu, "w", zipfile.ZIP_DEFLATED) as z:
                for f in sorted(out.rglob("*")):
                    if f.is_file():
                        z.write(f, Path(out.name) / f.relative_to(out))
        boyut = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
        return {"klasor": str(out), "zip": str(zip_yolu) if zip_yolu else "", "mb": round(boyut / 1e6, 1), "radar": len(slugs), "aday": len(aday)}
    finally:
        srv.shutdown()


def main():
    p = argparse.ArgumentParser(description="Paneli çift tıklanabilir demo klasörüne aktar")
    p.add_argument("--out", default=str(KOK / "demo_paylasim"), help="Çıktı klasörü")
    p.add_argument("--no-zip", action="store_true", help="ZIP üretme")
    a = p.parse_args()
    r = disa_aktar(Path(a.out), zip_yaz=not a.no_zip)
    print("Demo hazır:", r)


if __name__ == "__main__":
    main()
