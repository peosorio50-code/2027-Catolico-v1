// Teste das páginas da assinante no navegador, com o servidor.py de verdade por trás. Rode com: PYTHON=caminho/do/python node testes/teste_area.js
const { chromium, devices } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const RAIZ = path.join(__dirname, "..", "site"), TIPO = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".webmanifest": "application/manifest+json" };
let ok = 0, falhas = 0;
const confere = (n, c, extra) => { if (c) ok++; else { falhas++; console.log("FALHOU:", n, extra === undefined ? "" : extra); } };
const FOTOS = process.env.FOTOS;
(async () => {
  const PA = 20000 + process.pid % 20000, API = "http://localhost:" + PA;
  const py = spawn(process.env.PYTHON || "python3", [path.join(__dirname, "servidor_de_teste.py"), String(PA)], { stdio: ["ignore", "inherit", "inherit"] });
  let caiu = false; py.on("exit", () => { caiu = true; });
  const site = http.createServer((q, r) => {  // repassa /api e /teste para o servidor: assim o teste não depende do CORS, que tem teste próprio
    const u = decodeURIComponent(q.url.split("?")[0]);
    if (/^\/(api|teste)\//.test(u)) { const x = http.request(API + q.url, { method: q.method, headers: q.headers }, y => { r.writeHead(y.statusCode, y.headers); y.pipe(r); }); x.on("error", () => { r.writeHead(502); r.end(); }); return q.pipe(x); }
    const f = path.join(RAIZ, u.replace(/\/$/, "/index.html"));
    if (!f.startsWith(RAIZ) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": TIPO[path.extname(f)] || "text/plain" }); r.end(f.endsWith("config.js") ? fs.readFileSync(f) + '\nCFG.API=location.origin;CFG.SERVIDOR_PRONTO=true;CFG.CHECKOUT_MENSAL="https://pay.kiwify.com.br/x";' : fs.readFileSync(f));
  }).listen(0);
  const U = "http://localhost:" + site.address().port, b = await chromium.launch();
  const post = (u, j) => fetch(U + u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(j || {}) }).then(r => r.json());
  for (let i = 0; ; i++) { try { if ((await fetch(API + "/health")).ok) break; } catch (e) {} if (caiu || i > 100) { console.log("o servidor não subiu"); py.kill(); process.exit(1); } await new Promise(f => setTimeout(f, 200)); }
  const abre = async (u, op) => {
    const c = await b.newContext({ viewport: { width: 375, height: 720 }, reducedMotion: "reduce", ...op }), p = await c.newPage(); p.erros = []; p.fora = [];
    p.on("pageerror", e => p.erros.push(e.message));
    await p.route(/^https:\/\//, async r => { const x = r.request().url(); p.fora.push(x); if (/fonts\./.test(x) && !FOTOS) return r.abort(); if (/fonts\./.test(x)) return r.continue(); r.fulfill({ status: 200, contentType: "text/html", body: "ok" }); });
    // o servidor devolve o endereço de verdade do site: aqui ele vira o endereço do teste
    await p.route("**/api/ano/**", async r => { const x = await r.fetch(); r.fulfill({ response: x, body: (await x.text()).replaceAll("https://ano.meusantoprotetor.online", U) }); });
    if (u) await p.goto(U + u); return p;
  };
  const foto = async (p, n) => { if (FOTOS) { await p.waitForTimeout(500); await p.screenshot({ path: path.join(FOTOS, n + ".png"), fullPage: true }); } };
  const quiz = async p => { await p.click("#comecar"); for (const v of ["familia", "luta"]) { await p.waitForSelector(`[data-v="${v}"]`); await p.click(`[data-v="${v}"]`); } await p.waitForSelector("#f-nome"); await p.fill("#f-nome", "helena"); await p.click("#etapa .btn"); await p.fill("#n0", "Maria"); await p.click("#etapa .btn"); await p.click('[data-v="21"]'); await p.waitForSelector(".papel"); await p.locator(".papel").first().dispatchEvent("click"); await p.waitForSelector("#revelacao:not([hidden])"); };
  const larga = p => p.evaluate(() => document.documentElement.scrollWidth <= innerWidth);

  const GRUPOS = [async () => {  // 1. quiz → checkout → pagamento → obrigado → página da assinante
    const p = await abre("/"); await quiz(p); const nome = await p.textContent("#re-nome"); await p.click("#assinar"); await p.waitForURL(/pay\.kiwify/); const ref = new URL(p.url()).searchParams.get("s2");
    confere("o checkout leva o código", /^[a-z0-9]{16}$/.test(ref) && new URL(p.url()).searchParams.get("sck") === "ano-" + ref);
    await p.goto(U + "/obrigado.html"); await p.waitForTimeout(300); confere("antes de pagar, espera", await p.locator("#abrir").isHidden()); await foto(p, "obrigado");
    await post("/teste/paga", { order: "OK1", ref }); await p.waitForSelector("#abrir:not([hidden])", { timeout: 9000 }); await p.click("#abrir"); await p.waitForSelector("#area:not([hidden])");
    confere("a página abre com o santo sorteado e o nome", (await p.textContent("#sa-nome")) === nome && (await p.textContent("#ca-nome")).startsWith("Helena, reze com") && (await p.textContent("#ho-oracao")).includes("Maria")); confere("sem erro de script", !p.erros.length, p.erros);
    confere("a página da assinante não chama o Facebook", !p.fora.some(u => /facebook/.test(u)));
    await p.goto(U + "/minha.html"); await p.waitForSelector("#area:not([hidden])"); confere("volta sem o link completo, no mesmo aparelho", true);
  }, async () => {  // 2. uso da página
    const { t } = await post("/teste/nova", {}), p = await abre("/minha.html?t=" + t); await p.waitForSelector("#area:not([hidden])"); confere("cabe na tela", await larga(p)); await foto(p, "minha");
    await p.click("#pe-botao"); confere("pedido vazio avisa", (await p.textContent("#pe-erro")).length > 10);
    await p.fill("#texto", "Não aguento mais viver <img src=x onerror=window.xss=1>"); await p.click("#pe-botao"); await p.waitForSelector("#pe-pronta .oracao");
    confere("oração aparece, com o CVV antes", await p.locator('.apoio a[href="tel:188"]').isVisible() && await p.locator("#pe-form").isHidden()); await foto(p, "minha-crise");
    await p.reload(); await p.waitForSelector("#pe-pronta .oracao"); confere("recarregar mantém a oração e o CVV", await p.locator('.apoio a[href="tel:188"]').isVisible());
    await p.click("#gu-abrir"); await p.waitForSelector("[data-d]"); confere("guardadas", await p.locator("[data-d]").count() === 3 && await p.locator("[data-id]").count() === 1);
    await p.locator("[data-d] summary").first().click(); await p.waitForSelector("[data-d] .oracao"); await p.locator("[data-id] summary").click(); confere("o texto dela não vira código", (await p.textContent("[data-id] .seu")).includes("<img") && !(await p.evaluate(() => window.xss))); await foto(p, "minha-guardadas");
    await p.click(".apagar"); await p.click(".apagar"); await p.waitForFunction(() => !document.querySelector("[data-id]")); confere("apagar limpa também a de hoje", !(await p.locator("#pe-pronta .oracao").count()) && !(await p.locator(".apoio").count()));
    await p.fill("#an2", "zeca"); await p.click("#aj-mais"); await p.fill("#an3", "Rosa"); await p.selectOption("#aj-hora", "21"); await p.uncheck("#aj-email"); await p.click("#form-ajustes .btn"); await p.waitForFunction(() => document.getElementById("aj-feito").textContent);
    confere("ajustes mudam a oração de hoje", (await p.textContent("#ho-oracao")).includes("Zeca")); await p.reload(); await p.waitForSelector("#area:not([hidden])"); confere("ajustes ficaram", (await p.inputValue("#aj-hora")) === "21" && !(await p.isChecked("#aj-email")) && (await p.inputValue("#an3")) === "Rosa");
    confere("sem erro de script", !p.erros.length, p.erros);
  }, async () => {  // 3. compra sem quiz, encerrada, cancelada, link errado
    let t = (await post("/teste/nova", { semquiz: 1, email: "s@teste.com" })).t, p = await abre("/minha.html?t=" + t); await p.waitForURL(/\/\?t=/); confere("sem quiz vai para o sorteio", (await p.textContent(".chamada")).includes("confirmada")); await quiz(p); await p.waitForSelector("#abrir-area[href]");
    confere("no lugar da oferta, a página", await p.locator("#oferta").isHidden() && !(await p.locator("#assinar").isVisible())); await foto(p, "sorteio-pago"); await p.click("#abrir-area"); await p.waitForSelector("#area:not([hidden])"); confere("abriu com as respostas", (await p.textContent("#ho-oracao")).includes("Maria"));
    t = (await post("/teste/nova", { status: "cancelada", ate: "2026-01-01" })).t; p = await abre("/minha.html?t=" + t); await p.waitForFunction(() => /terminou/.test(document.body.textContent)); confere("encerrada não mostra oração", await p.locator("#area").isHidden());
    t = (await post("/teste/nova", { status: "cancelada" })).t; p = await abre("/minha.html?t=" + t); await p.waitForSelector("#aviso-plano:not([hidden])"); confere("cancelada mostra até quando vai", /aberta até \S+ de \S+/.test(await p.textContent("#aviso-plano")));
    p = await abre("/minha.html?t=abcdefabcdefabcdef"); await p.waitForSelector("#form-link"); await p.fill("#email", "s@teste.com"); await p.click("#form-link .btn"); await p.waitForFunction(() => /Se houver/.test(document.body.textContent)); confere("link errado: pede o link por e-mail", true); await foto(p, "link");
    p = await abre("/obrigado.html"); await p.waitForSelector("#sem:not([hidden])"); confere("obrigado sem código oferece o reenvio", true);
  }, async () => {  // 4. iPhone, tela pequena e notificação
    const { t } = await post("/teste/nova", {}); let p = await abre(null, { ...devices["iPhone 13"], defaultBrowserType: undefined }); await p.addInitScript(() => { delete window.PushManager; });
    await p.route("**/api/ano/area*", async r => { const x = await r.fetch(), j = await x.json(); r.fulfill({ json: { ...j, vapid: "BPx" } }); }); await p.goto(U + "/minha.html?t=" + t); await p.waitForSelector("#notificacao:not([hidden])"); confere("iPhone explica a Tela de Início", (await p.textContent("#no-texto")).includes("Tela de Início") && await p.locator("#no-botao").isHidden()); await foto(p, "minha-iphone");
    p = await abre("/minha.html?t=" + t, { viewport: { width: 320, height: 640 } }); await p.waitForSelector("#area:not([hidden])"); confere("cabe em 320 px", await larga(p)); confere("sem chave de notificação, o bloco não aparece", await p.locator("#notificacao").isHidden());
    const m = await (await fetch(U + "/manifest.webmanifest")).json(); confere("ícones existem", m.icons.every(i => fs.existsSync(path.join(RAIZ, i.src))) && !m.start_url);
    p = await abre("/minha.html?t=" + t, { permissions: ["notifications"] }); await p.waitForSelector("#area:not([hidden])"); const est = await p.evaluate(async () => { await navigator.serviceWorker.register("sw.js"); return (await navigator.serviceWorker.ready).active ? "ok" : ""; }); confere("o service worker instala", est === "ok");
  }];
  await Promise.all(GRUPOS.map((g, i) => g().catch(e => { falhas++; console.log("FALHOU no grupo", i + 1, e.message.split("\n").slice(0, 4).join(" | ")); })));
  // 5. IA fora do ar (depois dos outros, porque muda o servidor inteiro)
  const { t } = await post("/teste/nova", {}), p = await abre("/minha.html?t=" + t); await p.waitForSelector("#area:not([hidden])"); await post("/teste/ia", { ok: false });
  await p.fill("#texto", "meu marido me bateu"); await p.click("#pe-botao"); await p.waitForSelector("#pe-pronta .oracao"); confere("IA fora do ar: telefone, oração simples e nova tentativa", await p.locator('.apoio a[href="tel:180"]').isVisible() && await p.locator("#pe-form").isVisible() && (await p.inputValue("#texto")).length > 5);
  await post("/teste/ia", { ok: true }); await p.click("#pe-botao"); await p.waitForSelector("#pe-form", { state: "hidden" }); confere("depois a oração sai", (await p.textContent("#pe-pronta")).includes("Amém"));
  await b.close(); site.close(); py.kill("SIGINT"); console.log("páginas da assinante: " + ok + " ok, " + falhas + " falhas"); process.exit(falhas ? 1 : 0);
})();
