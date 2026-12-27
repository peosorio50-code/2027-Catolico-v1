/* Meu Santo do Ano: funções comuns às páginas. Não precisa editar; a configuração fica no config.js */
window.ANO = (function () {
  const C = window.CFG || {};
  const MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"];
  const NO_AR = !!C.DOMINIO && (location.hostname === C.DOMINIO || location.hostname.endsWith("." + C.DOMINIO));

  function ls(k, v) {
    try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {}
    return null;
  }
  function id(n) { let s = ""; while (s.length < n) s += Math.random().toString(36).slice(2); return s.slice(0, n); }
  function sessao() { let s = ls("ano_sessao"); if (!s) { s = id(20); ls("ano_sessao", s); } return s; }

  // guarda a primeira origem da visita (o anúncio) para mandar ao checkout
  const ORIGEM = (function () {
    const q = new URLSearchParams(location.search), o = {};
    ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "src", "fbclid"].forEach(k => { if (q.get(k)) o[k] = q.get(k).slice(0, 200); });
    if (Object.keys(o).length) { ls("ano_origem", JSON.stringify(o)); return o; }
    try { return JSON.parse(ls("ano_origem") || "{}") || {}; } catch (e) { return {}; }
  })();

  // contador próprio do servidor (o Meta descarta eventos personalizados de sites na categoria Religião)
  const contados = {};
  function track(ev, padrao, dados) {
    if (!NO_AR) return;
    if (!contados[ev]) {
      contados[ev] = 1;
      try {
        const b = JSON.stringify({ s: sessao(), e: ev, p: "ano", src: (ORIGEM.utm_source || ORIGEM.src || "").slice(0, 40) });
        if (navigator.sendBeacon) navigator.sendBeacon(C.API + "/api/evento", new Blob([b], { type: "text/plain" }));
        else fetch(C.API + "/api/evento", { method: "POST", body: b, keepalive: true });
      } catch (e) {}
    }
    try { if (padrao && window.fbq) fbq("track", padrao, dados || {}); } catch (e) {}
  }
  function pixel() {
    if (!C.PIXEL || !NO_AR) return;
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments) };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = []; t = b.createElement(e); t.async = !0;
      t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s) }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    fbq("init", C.PIXEL); fbq("track", "PageView");
  }
  function pede(caminho, corpo, ms) {  // sem corpo, é uma consulta (GET)
    const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), ms || 9000);
    return fetch(C.API + caminho, corpo ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo), signal: ctl.signal } : { signal: ctl.signal, cache: "no-store" })
      .then(r => r.json()).finally(() => clearTimeout(t));
  }

  const esc = t => String(t == null ? "" : t).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const nome = n => { n = String(n || "").trim().replace(/\s+/g, " ").slice(0, 40); return n ? n.charAt(0).toUpperCase() + n.slice(1) : ""; };
  const lista = n => n.length < 2 ? (n[0] || "") : n.slice(0, -1).join(", ") + " e " + n[n.length - 1];
  const data = (d, m) => (d === 1 ? "1º" : d) + " de " + MESES[m - 1];
  const reais = v => v.toFixed(2).replace(".", ",").replace(/,00$/, "");
  function sorteio(n) {  // número inteiro ao acaso entre 0 e n-1
    try { const a = new Uint32Array(1), lim = Math.floor(4294967296 / n) * n; do crypto.getRandomValues(a); while (a[0] >= lim); return a[0] % n; } catch (e) { return Math.floor(Math.random() * n); }
  }
  function embaralha(v) { v = v.slice(); for (let i = v.length - 1; i > 0; i--) { const j = sorteio(i + 1); [v[i], v[j]] = [v[j], v[i]]; } return v; }

  return { C, NO_AR, ls, id, ORIGEM, track, pixel, pede, esc, nome, lista, data, reais, embaralha };
})();
