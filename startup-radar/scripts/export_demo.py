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
import kesif  # noqa: E402
import radar  # noqa: E402
import web_app  # noqa: E402

WEB = KOK / "web"
SAYFALAR = ["index.html", "kesif.html", "radar.html", "atlas.html", "takip.html"]

SHIM_JS = r"""/* Demo (salt okunur + offline Keşif/Scout destekli) ağ katmanı */
(function () {
  const DATA = window.__DEMO_DATA || {};
  const realFetch = window.fetch ? window.fetch.bind(window) : null;
  const json = (obj, status) => new Response(JSON.stringify(obj), { status: status || 200, headers: { "Content-Type": "application/json" } });
  window.__DEMO_MODE__ = true;

  const IC_RE_LIST = [
    /(^|[^\p{L}\p{N}_])(tüpraş[\p{L}\p{N}_']*|tupras[\p{L}\p{N}_']*|koç\s+holding|koc\s+holding|koç|koc|entek[\p{L}\p{N}_']*|aygaz[\p{L}\p{N}_']*|opet[\p{L}\p{N}_']*|izmit\s+rafineri[\p{L}\p{N}_']*|izmir\s+rafineri[\p{L}\p{N}_']*|kırıkkale\s+rafineri[\p{L}\p{N}_']*|kirikkale\s+rafineri[\p{L}\p{N}_']*|batman\s+rafineri[\p{L}\p{N}_']*|aliağa[\p{L}\p{N}_']*|aliaga[\p{L}\p{N}_']*|körfez[\p{L}\p{N}_']*|korfez[\p{L}\p{N}_']*|koçdiligence|bt\s*port)(?=$|[^\p{L}\p{N}_])/giu
  ];
  const ATLAS_KAT_HARITA = {
    robotics_drones: ["atex_robot_drone_kapali_alan", "Robotik & İHA", "robotik-drone"],
    ndt_integrity: ["ut_ndt_korozyon", "İleri NDT & Korozyon", "ndt-muayene"],
    iiot_edge_loto: ["iiot_kablosuz_vana_titresim", "IIoT, Edge & LOTO", "iiot-sensor"],
    ot_cyber: ["ot_siber_guvenlik", "OT Siber Güvenlik", "ot-siber"],
    industrial_ai_rag: ["kestirimci_bakim_ai_ikiz", "Endüstriyel & Bilgi AI", "endustriyel-ai"],
    vision_digital_twin: ["dijital_ikiz_3d_pid", "Görüntü AI & 3B İkiz", "dijital-ikiz-3d"],
    hydrogen: ["hidrojen_elektroliz", "Hidrojen Ekonomisi", "enerji-dekarb"],
    ccus: ["ccus_karbon_yakalama", "Karbon Yakalama & CCUS", "enerji-dekarb"],
    low_carbon_fuels: ["saf_dusuk_karbon_yakit", "SAF / e-Yakıt", "enerji-dekarb"],
    industrial_efficiency: ["endustriyel_verimlilik_ayristirma", "Verimlilik, Su & Membran", "enerji-dekarb"],
    storage_heat: ["enerji_depolama_isi", "Depolama, Isı & GES", "enerji-dekarb"]
  };
  const cleanDom = (u) => {
    try { return new URL(String(u || "").includes("://") ? u : "https://" + u).hostname.replace(/^www\./, "").toLowerCase(); }
    catch (_) { return ""; }
  };
  const normName = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9çğıöşü]+/gi, "");
  const fmtUsdKisa = (v) => {
    const n = Number(v);
    if (!n || isNaN(n)) return "";
    if (n >= 1e9) return (n / 1e9).toFixed(1) + " mlr $";
    if (n >= 1e6) return (n / 1e6).toFixed(1) + " mn $";
    if (n >= 1e3) return Math.round(n / 1e3) + " bin $";
    return Math.round(n) + " $";
  };

  function offlineBaglamAra(body) {
    const ham = String((body && body.baglam) || "").trim();
    const secKat = String((body && body.kategori) || "").trim();
    let temiz = ham;
    const maskelenen = [];
    IC_RE_LIST.forEach((rx) => {
      temiz = temiz.replace(rx, (full, pre, term) => {
        if (term && !maskelenen.some((x) => x.toLowerCase() === term.toLowerCase())) maskelenen.push(term);
        return (pre || "") + " ";
      });
    });
    temiz = temiz.replace(/\s{2,}/g, " ").trim();
    const kucuk = (temiz || ham).toLowerCase();

    const rules = DATA.kesif_rules || [];
    const matched = [];
    rules.forEach((kr) => {
      if (secKat && kr.kod === secKat) { matched.push([100, kr]); return; }
      let p = 0;
      (kr.tetikleyiciler || []).forEach((t) => { if (kucuk.includes(String(t).toLowerCase())) p += t.length >= 4 ? 3 : 2; });
      if (p > 0) matched.push([p, kr]);
    });
    matched.sort((a, b) => b[0] - a[0]);
    const ana = matched.length ? matched[0][1] : null;
    const sorgular = ana ? [...(ana.sorgular || [])] : [(temiz.replace(/[^a-zA-Z0-9 _-]/g, " ").trim().split(/\s+/).slice(0, 6).join(" ") || "industrial inspection sensor") + " industrial startup technology"];
    if (matched.length > 1 && matched[1][0] >= 2 && matched[1][1].sorgular && !sorgular.includes(matched[1][1].sorgular[0])) {
      sorgular.push(matched[1][1].sorgular[0]);
    }

    let ortam = "Rafineri / Proses Sahası (ATEX Öncelikli)";
    if (/(ges|güneş|gunes|solar|pv|fotovoltaik|res|rüzgar)/.test(kucuk)) ortam = "GES / Yenilenebilir Enerji Sahası (ATEX Muaf / Dış Ortam IP65+)";
    else if (/(scada|plc|dcs|siber|cyber|yazılım|historian|\bpi\b)/.test(kucuk)) ortam = "OT / BT Yazılım & Kontrol Ağı (Air-Gapped / On-Prem Öncelikli)";

    const analiz = {
      temiz_baglam: temiz,
      maskelenen_ic_terimler: maskelenen,
      gizlilik_kalkani_aktif: true,
      kategori_kodu: ana ? ana.kod : "genel_endustriyel",
      kategori_baslik: ana ? ana.baslik : "Genel Endüstriyel Dijitalleşme & Deep-Tech",
      tahmini_alan: ana ? ana.alan : "endustriyel-ai",
      saha_ortami: ortam,
      saha_ipucu: ana ? ana.saha_ipucu : "Saha koşullarına göre ATEX gereksinimi ve On-Prem/OT entegrasyon mimarisi PoC öncesinde doğrulanmalıdır.",
      dis_sorgular: sorgular.slice(0, 3)
    };

    const radarMap = ((DATA.state || {}).radar) || {};
    const radarDom = {};
    Object.values(radarMap).forEach((r) => { const d = cleanDom(r.web); if (d) radarDom[d] = r; });
    const portfoyList = ((DATA.state || {}).portfoy) || [];
    const havuzMap = {};
    (((DATA.havuz || {}).adaylar) || []).forEach((h) => { if (h.id) havuzMap[h.id] = h; });

    function durumBul(adV, domV) {
      const rK = radarDom[domV];
      const pfK = portfoyList.find((p) => normName(p.ad) === normName(adV));
      const hK = havuzMap[domV];
      let durum = "Yeni Keşif Adayı", skor = null;
      if (rK) { durum = "Radarda (" + (rK.oneri || "İnceleniyor") + ")"; skor = rK.skor; }
      else if (pfK) { durum = "Portföyde (" + (pfK.asama || "Kayıtlı") + ")"; }
      else if (hK && hK.durum === "tamam") { durum = "Aday Havuzunda Hazır"; skor = hK.on_skor; }
      return { rK, pfK, hK, durum, skor };
    }

    const hedefKat = analiz.kategori_kodu;
    const hedefAlan = analiz.tahmini_alan;
    const gorulen = new Set();
    const adaylar = [];

    (DATA.kesif_catalog || []).forEach((c) => {
      let sk = 0;
      const ets = [];
      if (c.kategori === hedefKat) sk += 42;
      else if (hedefAlan && c.alan === hedefAlan) sk += 14;
      (c.etiketler || []).forEach((et) => { if (kucuk.includes(String(et).toLowerCase())) { sk += 18; ets.push(et); } });
      if (kucuk.includes(String(c.ad || "").toLowerCase())) { sk += 55; ets.push(c.ad); }
      if (c.ulke && kucuk.length >= 4 && kucuk.includes(c.ulke.toLowerCase())) { sk += 16; ets.push(c.ulke); }
      if (c.yatirimcilar) {
        c.yatirimcilar.split(",").forEach((inv) => {
          const iv = inv.trim();
          if (iv.length >= 4 && kucuk.includes(iv.toLowerCase())) { sk += 22; ets.push(iv); }
        });
      }
      if (sk <= 0) return;
      const dom = cleanDom(c.web);
      gorulen.add(dom);
      const st = durumBul(c.ad, dom);
      adaylar.push({
        ad: c.ad, web: c.web, domain: dom, ulke: c.ulke, kurulus: c.kurulus,
        asama: c.asama || "", fonlama: c.fonlama || "", fon_usd: c.fon_usd,
        yatirimcilar: c.yatirimcilar || "", alan: c.alan, alt_alan: c.alt_alan || "",
        atlas_tema: c.atlas_tema || "", mimari: c.mimari || "", atex: c.atex, trl: c.trl,
        neden_uygun: c.neden_uygun, eslesen_etiketler: ets.length ? ets : [c.kategori],
        uyum_puani: Math.min(99, 55 + Math.floor(sk / 2)),
        durum_etiketi: st.durum, radarda: !!st.rK, portfoyde: !!st.pfK, havuzda: !!st.hK,
        mevcut_skor: st.skor, kaynak_tipi: "Endüstriyel Deep-Tech Kataloğu (Offline)"
      });
    });

    const atlasCos = (((DATA.atlas || {}).team || {}).companies) || [];
    atlasCos.forEach((ac) => {
      const webU = (ac.website || "").trim();
      const dom = cleanDom(webU);
      if (!webU || !dom || gorulen.has(dom)) return;
      const th = ac.theme || "";
      const mapInfo = ATLAS_KAT_HARITA[th] || ["", "Teknoloji İstihbaratı", "enerji-dekarb"];
      const adV = (ac.name || "").trim();
      let sk = 0;
      const ets = [];
      if (mapInfo[0] && mapInfo[0] === hedefKat) { sk += 38; ets.push(mapInfo[1]); }
      if (adV && kucuk.includes(adV.toLowerCase())) { sk += 55; ets.push(adV); }
      else if (kucuk.includes(mapInfo[1].toLowerCase()) || (th && kucuk.includes(th))) { sk += 24; ets.push(mapInfo[1]); }
      if (sk <= 0) return;
      gorulen.add(dom);
      const st = durumBul(adV, dom);
      const amtStr = fmtUsdKisa(ac.total_funding_usd || ac.latest_round_usd);
      let neden = "Atlas İstihbarat (" + mapInfo[1] + ") adayı";
      if (ac.latest_round || amtStr) neden += " · Son tur: " + (ac.latest_round || ac.stage || "Tur") + (amtStr ? " · " + amtStr : "") + (ac.latest_round_date ? " (" + ac.latest_round_date + ")" : "");
      if (ac.description) neden += ". " + String(ac.description).slice(0, 170);
      if (ac.latest_round_usd || ac.total_funding_usd) sk += 6;
      adaylar.push({
        ad: adV, web: webU, domain: dom, ulke: ac.country || "Küresel", kurulus: ac.founded,
        asama: ac.stage || ac.latest_round || "", fonlama: amtStr, fon_usd: ac.total_funding_usd || ac.latest_round_usd,
        yatirimcilar: ac.investors || "", alan: ac.alan || mapInfo[2], alt_alan: mapInfo[1],
        atlas_tema: th, mimari: ac.deployment || "", atex: ac.atex || "Teyit edilmedi", trl: ac.trl || "TRL 7-9",
        neden_uygun: neden, eslesen_etiketler: ets.length ? ets : [mapInfo[1]],
        uyum_puani: Math.min(96, 52 + Math.floor(sk / 2)),
        durum_etiketi: st.durum, radarda: !!st.rK, portfoyde: !!st.pfK, havuzda: !!st.hK,
        mevcut_skor: st.skor, kaynak_tipi: "Atlas İstihbarat Radarı (Offline)"
      });
    });

    const aramaModu = (body && body.arama_modu) || "tumu";
    function siniflaAday(c) {
      const as = String(c.asama || "").toLowerCase();
      const trl = String(c.trl || "").toUpperCase();
      const mim = String(c.mimari || "").toLowerCase();
      const atex = String(c.atex || "").toLowerCase();
      const kur = Number(c.kurulus || 2018);
      const fon = c.fon_usd != null ? Number(c.fon_usd) : null;
      const isOlgun = as.includes("public") || as.includes("kurumsal") || as.includes("gelirle") || as.includes("series d") || as.includes("series e") || as.includes("series f") || (as === "scale-up" && (fon === null || kur <= 2010)) || (as === "growth" && fon === null) || (kur <= 2007 && (fon || 0) >= 20000000);
      const isPoc = !isOlgun && (as.includes("series b+") || as.includes("series c") || as.includes("scale-up") || as.includes("growth") || (fon || 0) >= 50000000);
      const tip = isOlgun ? "olgun_vendor" : (isPoc ? "poc_scaleup" : "startup");
      const etiket = isOlgun ? "Olgun Vendor / OEM" : (isPoc ? "PoC Hazır Scale-Up" : "Erken/Büyüme Startup");
      const modlar = [];
      if (tip === "startup" || (tip === "poc_scaleup" && as.includes("series b") && kur >= 2015)) modlar.push("startup");
      if ((trl.includes("TRL 7") || trl.includes("TRL 8") || trl.includes("TRL 9")) && (mim.includes("on-prem") || mim.includes("lokal") || mim.includes("raas") || !atex.includes("yok"))) modlar.push("poc");
      if (tip === "olgun_vendor" || (tip === "poc_scaleup" && trl.includes("TRL 9"))) modlar.push("vendor");
      return { tip, etiket, modlar };
    }
    const modEtiketMap = {
      tumu: "Karma Keşif (PoC + Startup + Vendor)",
      poc: "PoC Arama (Hızlı Saha Pilotu, TRL 7-9)",
      startup: "Startup Arama (Erken/Büyüme Deep-Tech & CVC)",
      vendor: "Vendor Arama (TRL 9 Olgun Tedarikçi & OEM)"
    };
    analiz.arama_modu = aramaModu;
    analiz.arama_modu_etiketi = modEtiketMap[aramaModu] || modEtiketMap.tumu;

    adaylar.forEach((a) => {
      const s = siniflaAday(a);
      a.cozum_tipi = s.tip;
      a.cozum_etiketi = s.etiket;
      a.uygun_modlar = s.modlar;
    });
    adaylar.sort((a, b) => {
      if (aramaModu !== "tumu") {
        const am = (a.uygun_modlar || []).includes(aramaModu) ? 1 : 0;
        const bm = (b.uygun_modlar || []).includes(aramaModu) ? 1 : 0;
        if (am !== bm) return bm - am;
      }
      return b.uyum_puani - a.uyum_puani;
    });

    const targetTheme = (ana && ana.atlas_tema) || "";
    const terms = (kucuk.match(/[a-z0-9çğıöşü-]{3,}/g) || []).slice(0, 5);
    const atlasNews = (((DATA.atlas || {}).team || {}).news) || [];
    const canliIpuclari = atlasNews
      .filter((n) => (targetTheme && n.theme === targetTheme) || terms.some((t) => (n.title || "").toLowerCase().includes(t)))
      .slice(0, 10)
      .map((n) => ({
        baslik: n.title || "",
        link: n.url || "",
        kaynak: n.publisher || "Atlas Arşivi",
        kaynak_tier: n.source_tier === 1 ? "Tier-1 Uzman Yayın" : "Tier-2 Sektör Basını",
        tarih: n.date || "",
        kanal: "Atlas Arşiv Sinyali",
        ozet: (n.company ? "Eşleşen Şirket: " + n.company + " · " : "") + "Offline demo arşivi haberi",
        aday_domain: ""
      }));

    const bolgeTanim = [
      { kod: "asya", etiket: "Asya / APAC Pazarı", re: /(asya|asia|apac|japon|japan|kore|korea|singap|tayvan|taiwan|çin|cin|china|hindistan|india|israil|israel)/i, ulkeler: ["Japonya", "Singapur", "Güney Kore", "Tayvan", "Çin", "Hindistan", "İsrail", "Avustralya"] },
      { kod: "avrupa", etiket: "Avrupa Pazarı", re: /(avrupa|europe|almanya|germany|ingiltere|birleşik krallık|isviçre|hollanda|norveç|fransa|isveç|finlandiya|ispanya)/i, ulkeler: ["Almanya", "Birleşik Krallık", "İsviçre", "Hollanda", "Norveç", "Fransa", "İsveç", "Finlandiya", "İspanya", "Belçika", "Avusturya", "İtalya", "Letonya", "İrlanda"] },
      { kod: "kuzey_amerika", etiket: "Kuzey Amerika Pazarı", re: /(kuzey amerika|north america|\babd\b|\busa\b|kanada|canada)/i, ulkeler: ["ABD", "Kanada"] }
    ];
    let bolgeKod = "kuresel", bolgeEtiket = "Küresel", bolgeUlkeler = [];
    for (const b of bolgeTanim) {
      if (b.re.test(kucuk)) { bolgeKod = b.kod; bolgeEtiket = b.etiket; bolgeUlkeler = b.ulkeler; break; }
    }
    const seciliListe = bolgeKod !== "kuresel" ? adaylar.filter((a) => bolgeUlkeler.includes(a.ulke)) : adaylar;
    const disariListe = bolgeKod !== "kuresel" ? adaylar.filter((a) => !bolgeUlkeler.includes(a.ulke)).slice(0, 5) : [];

    return {
      ok: true,
      tarih: (DATA.meta && DATA.meta.tarih) || "",
      analiz: analiz,
      bolge_bilgisi: { kod: bolgeKod, etiket: bolgeEtiket, ulkeler: bolgeUlkeler, birincil_ulkeler: [] },
      alt_ajanlar: [
        { kod: "ajan1_katalog", ad: "Ajan-1 · Katalog & Hafıza (Demo)", gorev: "Offline katalog ve bölge filtresi", bulunan: seciliListe.length, sure_ms: 12, token: 0, durum: "tamam", ozet: seciliListe.length + " bölgesel aday eşleşti." },
        { kod: "ajan3_basin", ad: "Ajan-3 · Atlas Arşivi (Demo)", gorev: "Yerel haber arşivi eşleştirme", bulunan: canliIpuclari.length, sure_ms: 8, token: 0, durum: "tamam", ozet: canliIpuclari.length + " arşiv sinyali bulundu." }
      ],
      token_kullanimi: 0,
      sure_ms: 20,
      adaylar: seciliListe.slice(0, 40),
      kuresel_referanslar: disariListe,
      canli_ipuclari: canliIpuclari,
      havuza_eklenenler: []
    };
  }

  window.fetch = function (input, opts) {
    const raw = typeof input === "string" ? input : (input && input.url) || "";
    const method = ((opts && opts.method) || "GET").toUpperCase();
    if (raw.indexOf("/api/") === -1) return realFetch ? realFetch(input, opts) : Promise.reject(new Error("offline"));
    const u = new URL(raw, "http://demo.local");
    const p = u.pathname;
    if (method === "POST" && p === "/api/kesif/baglam_ara") {
      let body = {};
      try { body = JSON.parse((opts && opts.body) || "{}"); } catch (_) {}
      return Promise.resolve(json(offlineBaglamAra(body)));
    }
    if (method === "POST" && p === "/api/scout") {
      let body = {};
      try { body = JSON.parse((opts && opts.body) || "{}"); } catch (_) {}
      const dom = cleanDom(body.url || "");
      const cached = (DATA.aday || {})[dom];
      if (cached) return Promise.resolve(json({ ok: true, scout: cached }));
      return Promise.resolve(json({ ok: false, error: "Demo sürümde yalnızca önbellekteki adaylar Stüdyo'da taranabilir; yeni canlı web taraması kapalıdır." }, 403));
    }
    if (method === "POST" && p === "/api/expert_opinion") {
      let body = {};
      try { body = JSON.parse((opts && opts.body) || "{}"); } catch (_) {}
      const ad = String(body.ad || "Aday Startup");
      const adLow = ad.toLowerCase();
      const radarRec = Object.values((DATA.radar && DATA.radar.radar) || {}).find((r) => (r.ad || "").toLowerCase() === adLow);
      const cp = body.cvc_puanlar || {};
      const cvcSkor = Math.round(((Number(cp.asama_degerleme_uyumu || 3) * 25 + Number(cp.stratejik_sinerji || 3) * 25 + Number(cp.sendikasyon_kalitesi || 3) * 20 + Number(cp.teknolojik_hendek_moat || 3) * 15 + Number(cp.cikis_exit_potansiyeli || 3) * 15) / 5.0) * 10) / 10;
      const baseUzm = (radarRec && radarRec.uzman_yorumu) || {
        karar_etiketi: "KOŞULLU GO (Eksikleri Teyit Et)",
        kanit_guveni: "Orta (Demo)",
        ozet_gorus: ad + " için Demo modunda puan bazlı ön değerlendirme güncellendi (CVC: " + cvcSkor + "/100).",
        ilgili_ekipler: ["Açık İnovasyon Ekibi", "Tüpraş Ventures", "İlgili Rafineri Birimi"],
        ilerleme_adimlari: [
          { adim: "1. İlk Eleme & 30 Dk Teknik Görüşme", detay: "ATEX / on-prem mimari ve PoC bütçe teyidi." },
          { adim: "2. Dar Kapsamlı PoC Kurgusu", detay: "İzmit veya İzmir sahasında ölçülebilir KPI tanımlama." },
          { adim: "3. Sözleşme & BT Güvenliği Kapısı", detay: "NDA + SRM / KoçDiligence onayı." }
        ],
        ticari_ve_cvc_stratejisi: "PoC doğrulaması ve Tüpraş Ventures takip değerlendirmesi (CVC: " + cvcSkor + "/100).",
        kritik_esikler: ["ATEX / IECEx ve on-prem mimari teyidi."]
      };
      const baseVen = (radarRec && radarRec.ventures_uzman_yorumu) || {
        karar_etiketi: cvcSkor >= 80 ? "IC GÜNDEMİ (GO)" : (cvcSkor >= 68 ? "STRATEJİK İZLEME" : "PAS / YATIRIMA UYGUN DEĞİL"),
        kanit_guveni: "Orta (Demo)",
        ozet_gorus: ad + ", Demo CVC puanlamasında " + cvcSkor + "/100 seviyesindedir. Sendikasyon ve portföy sinerjisi canlı ortamda doğrulanmalıdır.",
        ilgili_ekipler: ["Tüpraş Ventures Yatırım Ekibi", "Emerald LP / Sendikasyon Kanalı", "Tüpraş Açık İnovasyon (Saha Doğrulama)", "Koç Holding Hukuk & IP DD"],
        ilerleme_adimlari: [
          { adim: "1. Kurucu, Cap Table & Değerleme Görüşmesi", detay: "Pre-money değerleme, runway ve tur takvimini netleştirin." },
          { adim: "2. Açık İnovasyon + Emerald Sendikasyon Doğrulaması", detay: "Lighthouse rafineri değeri ve eş-yatırımcı referansı alın." },
          { adim: "3. IC Deal Teaser, IP/FTO & Hukuki DD", detay: "Patent sahipliği ve portföy çakışma kontrolünü tamamlayın." }
        ],
        ticari_ve_cvc_stratejisi: "Tüpraş Ventures CVC IC çerçevesinde değerlendirme (Skor: " + cvcSkor + "/100).",
        kritik_esikler: ["Değerleme, ARR/brüt marj ve portföy çakışma kontrolü."]
      };
      return Promise.resolve(json({ ok: true, uzman_yorumu: baseUzm, ventures_uzman_yorumu: baseVen, tupras_ventures: { cvc_skor: cvcSkor } }));
    }
    if (method !== "GET") {
      return Promise.resolve(json({ ok: false, error: "Demo (salt okunur) sürümde bu işlem kapalı. Canlı sürümde kullanılabilir." }, 403));
    }
    if (p === "/api/state") return Promise.resolve(json(DATA.state));
    if (p === "/api/radar") return Promise.resolve(json(DATA.radar));
    if (p === "/api/takip") return Promise.resolve(json(DATA.takip));
    if (p === "/api/kesif/havuz") return Promise.resolve(json(DATA.havuz));
    if (p === "/api/kesif/oturumlar") return Promise.resolve(json({ ok: true, oturumlar: [], son_oturum: null }));
    if (p === "/api/studyo/taslak") return Promise.resolve(json({ ok: true, taslak: null, taslaklar: [] }));
    if (p === "/api/veritabani/durum") return Promise.resolve(json({ ok: true, db_yolu: "demo_salt_okunur", db_boyut_kb: 0, sayilar: { radar: Object.keys((DATA.radar && DATA.radar.radar) || {}).length, aday_havuzu: (((DATA.havuz || {}).adaylar) || []).length, kesif_oturumlari: 0, alt_ajan_loglari: 0, studyo_taslaklari: 0 }, senkron_gecmisi: [], ayarlar: {}, onerilen_drive_klasoru: "", apps_script_sablonu: "" }));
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
    bar.textContent = "Demo anlık görüntüsü · " + (DATA.meta && DATA.meta.tarih || "") + " · salt okunur (Bağlam Odaklı Arama & önbellekli analiz çevrimdışı aktif; kaydetme kapalı).";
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
            "kesif_rules": kesif.BAGLAM_KURAL_SETI,
            "kesif_catalog": kesif.ENDUSTRIYEL_STARTUP_KATALOGU,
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
            "Tüpraş Startup Radar - İnteraktif Çevrimdışı Demo (salt okunur anlık görüntü)\n"
            f"Oluşturulma: {data['meta']['tarih']}\n\n"
            "Sunum İçin Önerilen Sayfa Akışı (çift tıklayarak açın, Chrome / Edge önerilir):\n"
            "  1) radar.html  -> Değerlendirilen 29 startup, PoC/CVC skor matrisi ve one-pager raporları\n"
            "  2) atlas.html  -> Atlas Açık İnovasyon & Dekarbonizasyon İstihbaratı (11 tema, 285 şirket, 1.493 haber)\n"
            "  3) kesif.html  -> Bağlam Odaklı Startup Arama (18 saha kümesi & 127 katalog şirketiyle ÇEVRİMDIŞI çalışır!)\n"
            "  4) index.html  -> Startup Stüdyosu (önbellekteki 48 aday ve radardaki 29 şirket incelenebilir)\n"
            "  5) takip.html  -> 60 şirketlik Kurumsal Portföy Hafızası, NDA/PoC ve aksiyon takibi\n\n"
            "Notlar:\n"
            "- İnternet gerekmez; yalnızca yazı tipleri çevrimiçiyken yüklenir.\n"
            "- Kaydetme, canlı web taraması ve yeni URL ekleme bu sürümde kapalıdır.\n"
            "- İç kullanım içindir; Atlas 'Ekip İçi' profili lisanslı veri içerir, kurum dışına göndermeyin.\n",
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
