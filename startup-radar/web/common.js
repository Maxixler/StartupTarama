/* common.js – Tüpraş Startup Radar UI/UX Pro Max Ortak Yardımcıları (SVG İkonlar, Tema, Komut Paleti, API) */
window.KARAR_DURUMLARI = ["Aday", "İnceleniyor", "Kısa Liste", "Görüşme Önerildi", "Elendi"];

/* 1. Tema Yönetimi (Flash önlemek için erken yüklenir) */
(function initTheme() {
  const saved = localStorage.getItem("tr_theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
})();

window.toggleTheme = function () {
  const cur = document.documentElement.getAttribute("data-theme") || "dark";
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("tr_theme", next);
  const btn = document.getElementById("themeToggleBtn");
  if (btn) {
    btn.innerHTML = window.icon(next === "dark" ? "sun" : "moon", 15) + `<span class="hide-sm">${next === "dark" ? "Açık" : "Koyu"}</span>`;
    btn.setAttribute("aria-label", next === "dark" ? "Açık temaya geç" : "Koyu temaya geç");
  }
};

/* 2. Lucide / Heroicons Tarzı Vektörel SVG İkon Seti (Emoji Slop Önleyici) */
const SVG_PATHS = {
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  compass: '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  folder: '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
  moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
  cpu: '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
  shield: '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
  sliders: '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  alert: '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
  external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
  "file-text": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
  edit: '<path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>',
  trash: '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>',
  plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
  refresh: '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
  play: '<polygon points="6 3 20 12 6 21 6 3"/>',
  layers: '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
  sparkle: '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  "chevron-left": '<path d="m15 18-6-6 6-6"/>',
  "chevron-right": '<path d="m9 18 6-6-6-6"/>',
  printer: '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><path d="M6 9V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6"/><rect x="6" y="14" width="12" height="8" rx="1"/>',
  table: '<path d="M12 3v18"/><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/>',
  grid: '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
  briefcase: '<rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
  monitor: '<rect width="20" height="14" x="2" y="3" rx="2"/><line x1="8" x2="16" y1="21" y2="21"/><line x1="12" x2="12" y1="17" y2="21"/>',
  bookmark: '<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/>',
  clock: '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
  globe: '<circle cx="12" cy="12" r="10"/><line x1="2" x2="22" y1="12" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
  flame: '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
  scale: '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
  bot: '<rect width="18" height="10" x="3" y="11" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4"/><line x1="8" y1="16" x2="8" y2="16"/><line x1="16" y1="16" x2="16" y2="16"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
  file: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
  undo: '<path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/>',
};

window.icon = function (name, size = 15, extraClass = "") {
  const body = SVG_PATHS[name] || SVG_PATHS.info;
  return `<svg class="ui-icon ${extraClass}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
};

/* 3. Güvenli Metin & Emoji Temizleyici Yardımcılar */
window.esc = function (s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
};

window.stripLeadingEmoji = function (s) {
  return String(s ?? "")
    .replace(/^[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}\s]+/gu, "")
    .trim();
};

window.cleanDecisionBadge = function (rawLabel) {
  if (!rawLabel) return "";
  const raw = String(rawLabel);
  const text = window.stripLeadingEmoji(raw) || raw;
  const isGo = raw.includes("🟢") || /^GO\b/i.test(text);
  const isNoGo = raw.includes("🔴") || /NO-GO|ELE/i.test(text);
  const cls = isGo ? "b-green" : isNoGo ? "b-red" : "b-amber";
  const dotCls = isGo ? "dot-green" : isNoGo ? "dot-red" : "dot-amber";
  return `<span class="badge ${cls}"><span class="status-dot ${dotCls}"></span>${window.esc(text)}</span>`;
};

window.cleanSourceLabel = function (rawLabel) {
  const clean = window.stripLeadingEmoji(rawLabel || "");
  return clean || "Kanıt";
};

window.kararDurumBadge = function (durum) {
  const d = window.stripLeadingEmoji(durum || "Aday") || "Aday";
  const cls =
    d === "Görüşme Önerildi"
      ? "b-green"
      : d === "Kısa Liste"
      ? "b-teal"
      : d === "İnceleniyor"
      ? "b-blue"
      : d === "Elendi"
      ? "b-red"
      : "b-gray";
  return `<span class="badge ${cls}">${window.esc(d)}</span>`;
};

/* 4. Toast Bildirimi (WCAG aria-live="polite") */
window.showToast = function (msg, isError = false) {
  const t = document.getElementById("toast");
  if (!t) return;
  t.setAttribute("role", isError ? "alert" : "status");
  t.setAttribute("aria-live", "polite");
  t.innerHTML = `${window.icon(isError ? "alert" : "check", 16)} <span>${window.esc(window.stripLeadingEmoji(msg))}</span>`;
  t.className = `toast show ${isError ? "toast-err" : "toast-ok"}`;
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => t.classList.remove("show"), 3800);
};

/* 5. API İstemcisi */
window.apiGet = async function (url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok || data.ok === false) throw new Error(data.error || "API hatası");
  return data;
};

window.apiPost = async function (url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok || data.ok === false) throw new Error(data.error || "API hatası");
  return data;
};

/* 6. Komut Paleti (Ctrl+K / Cmd+K) ve Tema Butonu Başlatıcı */
document.addEventListener("DOMContentLoaded", () => {
  const curTheme = document.documentElement.getAttribute("data-theme") || "dark";
  const nav = document.querySelector(".nav-links");
  if (nav && !document.getElementById("themeToggleBtn")) {
    const cmdBtn = document.createElement("button");
    cmdBtn.type = "button";
    cmdBtn.className = "btn btn-sm btn-ghost";
    cmdBtn.title = "Hızlı Arama ve Komut Paleti (Ctrl+K)";
    cmdBtn.setAttribute("aria-label", "Hızlı Arama ve Komut Paleti");
    cmdBtn.onclick = () => window.openCommandPalette();
    cmdBtn.innerHTML = `${window.icon("search", 14)} <span class="hide-sm">Hızlı Geçiş</span> <kbd class="kbd">Ctrl&nbsp;K</kbd>`;
    nav.appendChild(cmdBtn);

    const tBtn = document.createElement("button");
    tBtn.type = "button";
    tBtn.id = "themeToggleBtn";
    tBtn.className = "btn btn-sm btn-ghost";
    tBtn.onclick = () => window.toggleTheme();
    tBtn.setAttribute("aria-label", curTheme === "dark" ? "Açık temaya geç" : "Koyu temaya geç");
    tBtn.innerHTML = `${window.icon(curTheme === "dark" ? "sun" : "moon", 15)} <span class="hide-sm">${curTheme === "dark" ? "Açık" : "Koyu"}</span>`;
    nav.appendChild(tBtn);
  }
});

window.openCommandPalette = async function () {
  let modal = document.getElementById("cmdPaletteModal");
  if (!modal) {
    modal = document.createElement("div");
    modal.id = "cmdPaletteModal";
    modal.className = "modal-backdrop";
    modal.innerHTML = `
      <div class="modal-box cmd-palette-box" role="dialog" aria-modal="true" aria-label="Hızlı Geçiş Komut Paleti">
        <div class="cmd-search-row">
          ${window.icon("search", 18)}
          <input id="cmdSearchInp" class="cmd-inp" type="text" placeholder="Startup adı, ülke, odak alanı veya sayfa ara..." autocomplete="off" />
          <kbd class="kbd kbd-btn" onclick="window.closeCommandPalette()">ESC</kbd>
        </div>
        <div id="cmdResultsList" class="cmd-results"></div>
      </div>
    `;
    modal.addEventListener("click", (e) => {
      if (e.target === modal) window.closeCommandPalette();
    });
    document.body.appendChild(modal);
    document.getElementById("cmdSearchInp").addEventListener("input", () => window.renderCommandResults());
  }
  modal.classList.add("open");
  const inp = document.getElementById("cmdSearchInp");
  inp.value = "";
  inp.focus();

  if (!window._cmdRadarCache) {
    try {
      const [st, at] = await Promise.all([
        window.apiGet("/api/state"),
        window.apiGet("/api/atlas?profile=team").catch(() => null),
      ]);
      window._cmdRadarCache = st.radar || {};
      window._cmdAlanCache = st.alanlar || {};
      window._cmdAtlasCompanies = (at && at.companies) || [];
    } catch (_) {
      window._cmdRadarCache = {};
      window._cmdAtlasCompanies = [];
    }
  }
  window.renderCommandResults();
};

window.closeCommandPalette = function () {
  const m = document.getElementById("cmdPaletteModal");
  if (m) m.classList.remove("open");
};

window.renderCommandResults = function () {
  const listEl = document.getElementById("cmdResultsList");
  if (!listEl) return;
  const q = ((document.getElementById("cmdSearchInp") || {}).value || "").toLowerCase().trim();
  const radarMap = window._cmdRadarCache || (window.STATE && window.STATE.radar) || {};
  const alanMap = window._cmdAlanCache || (window.STATE && window.STATE.alanlar) || {};

  const navItems = [
    { title: "Startup Araştır & Değerlendir Stüdyosu", sub: "Yeni URL tarama, OSINT ve puanlama ekranı", href: "/", icon: "search" },
    { title: "Keşif & Aday Havuzu", sub: "Bağlam odaklı arama, periyodik tarama ve RSS akışları", href: "/kesif.html", icon: "compass" },
    { title: "Değerlendirilenler & Kıyaslama Matrisi", sub: "Tablo/Kart görünümü, radar grafiği ve CVC analizi", href: "/radar.html", icon: "target" },
    { title: "Atlas Açık İnovasyon & Dekarbonizasyon İstihbaratı", sub: "11 tema, canlı haber, şirket profilleri, fon turları, TCO & mevzuat", href: "/atlas.html", icon: "globe" },
    { title: "Geçmiş Portföy & Takip Merkezi", sub: "60 şirketlik kurumsal hafıza, NDA/PoC ve aksiyonlar", href: "/takip.html", icon: "folder" },
    { title: "Güncel Radar CSV İndir", sub: "Türkçe Excel uyumlu tüm değerlendirmeler", href: "/api/download/csv", icon: "download" },
  ].filter((n) => !q || `${n.title} ${n.sub}`.toLowerCase().includes(q));

  const startups = Object.entries(radarMap)
    .filter(([slug, k]) => !q || `${k.ad} ${k.ulke} ${k.alan} ${k.alt_alan} ${k.ozet}`.toLowerCase().includes(q))
    .sort((a, b) => (b[1].skor || 0) - (a[1].skor || 0))
    .slice(0, 8);

  const atlasCos = (window._cmdAtlasCompanies || [])
    .filter((c) => q && `${c.name || ""} ${c.theme || ""} ${c.latest_round || ""}`.toLowerCase().includes(q))
    .slice(0, 6);

  let html = "";
  if (startups.length) {
    html += `<div class="cmd-group-title">Değerlendirilen Startup'lar (${startups.length})</div>`;
    html += startups
      .map(([slug, k]) => {
        const cvc = (((k.fincept || {}).tupras_ventures) || {}).cvc_skor || "-";
        return `
          <div class="cmd-item">
            <div class="cmd-item-main" onclick="window.location.href='/?load=${encodeURIComponent(slug)}'">
              <div class="cmd-item-title">${window.esc(k.ad)} <span class="muted">· ${window.esc(k.ulke)} · ${window.esc(alanMap[k.alan] || k.alan)}</span></div>
              <div class="cmd-item-sub">${window.esc((k.ozet || "").slice(0, 95))}...</div>
            </div>
            <div class="flex-gap">
              <span class="mono-pill">PoC ${k.skor}</span>
              <span class="mono-pill mono-pill-cvc">CVC ${cvc}</span>
              <a href="/?load=${encodeURIComponent(slug)}" class="btn btn-sm">Stüdyo</a>
              <a href="/radar.html?highlight=${encodeURIComponent(slug)}" class="btn btn-sm">Kıyasla</a>
            </div>
          </div>
        `;
      })
      .join("");
  }

  if (atlasCos.length) {
    html += `<div class="cmd-group-title">Atlas Dekarbonizasyon Şirketleri (${atlasCos.length})</div>`;
    html += atlasCos
      .map((c) => {
        const scoutHref = c.website ? `/?url=${encodeURIComponent(c.website)}&ad=${encodeURIComponent(c.name)}` : `/atlas.html`;
        return `
          <div class="cmd-item">
            <div class="cmd-item-main" onclick="window.location.href='${scoutHref}'">
              <div class="cmd-item-title">${window.esc(c.name)} <span class="muted">· ${window.esc(c.theme || "atlas")}</span></div>
              <div class="cmd-item-sub">${window.esc(c.latest_round || "Atlas Şirket Kaydı")} ${c.latest_round_date ? "· " + window.esc(c.latest_round_date) : ""}</div>
            </div>
            <div class="flex-gap">
              ${c.website ? `<a href="${scoutHref}" class="btn btn-sm btn-primary">Stüdyoda Tara</a>` : ""}
              <a href="/atlas.html" class="btn btn-sm">Atlas</a>
            </div>
          </div>
        `;
      })
      .join("");
  }

  if (navItems.length) {
    html += `<div class="cmd-group-title">Sayfalar & Hızlı İşlemler</div>`;
    html += navItems
      .map(
        (n) => `
        <a href="${n.href}" class="cmd-item">
          <div class="flex-gap">
            ${window.icon(n.icon, 16)}
            <div>
              <div class="cmd-item-title">${window.esc(n.title)}</div>
              <div class="cmd-item-sub">${window.esc(n.sub)}</div>
            </div>
          </div>
          ${window.icon("chevron-right", 15)}
        </a>
      `
      )
      .join("");
  }

  listEl.innerHTML = html || `<div class="muted text-center mt-sm mb-sm">Eşleşen sonuç bulunamadı.</div>`;
};

document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    window.openCommandPalette();
  } else if (e.key === "Escape") {
    window.closeCommandPalette();
  }
});
