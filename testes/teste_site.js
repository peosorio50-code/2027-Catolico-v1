// Teste ponta a ponta do site (quiz, sorteio, revelação, planos e checkout). Rode com: node testes/teste_site.js
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const RAIZ = path.join(__dirname, "..", "site"), TIPO = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };
let ok = 0, falhas = 0;
const confere = (n, c, extra) => { if (c) ok++; else { falhas++; console.log("FALHOU:", n, extra === undefined ? "" : extra); } };

// cada grupo tem o próprio servidor e a própria configuração, então os grupos rodam ao mesmo tempo
async function grupo(b, corpo) {
  let config = "";  // linhas extras no fim do config.js, para simular a configuração de verdade
  const srv = http.createServer((q, r) => {
    const f = path.join(RAIZ, decodeURIComponent(q.url.split("?")[0]).replace(/\/$/, "/index.html"));
    if (!f.startsWith(RAIZ) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": TIPO[path.extname(f)] || "text/plain" }); r.end(fs.readFileSync(f) + (f.endsWith("config.js") ? config : ""));
  }).listen(0);
  await new Promise(f => srv.once("listening", f));
  const URL0 = "http://localhost:" + srv.address().port + "/";
  const abre = async (extra, q, data) => {
    config = "\n" + (extra || ""); const c = await b.newContext({ viewport: { width: 375, height: 700 }, reducedMotion: "reduce" }), p = await c.newPage();
    p.erros = []; p.fora = []; p.on("pageerror", e => p.erros.push(e.message));
    await p.route(/^https:\/\//, r => { p.fora.push(r.request().url()); return /fonts\./.test(r.request().url()) ? r.abort() : r.fulfill({ status: 200, contentType: "text/html", body: "ok" }); });
    if (data) await p.clock.setFixedTime(new Date(data));
    await p.goto(URL0 + (q || "")); return p;
  };
  const responde = async (p, o) => {
    o = { intencao: "familia", ano: "luta", nome: "helena", nomes: ["Maria", "João"], hora: "6", ...o };
    await p.click("#comecar"); await p.click(`[data-v="${o.intencao}"]`); await p.waitForSelector('[data-v="' + o.ano + '"]'); await p.click(`[data-v="${o.ano}"]`);
    await p.waitForSelector("#f-nome"); await p.fill("#f-nome", o.nome); await p.click("#etapa .btn");
    for (let i = 0; i < o.nomes.length; i++) await p.fill("#n" + i, o.nomes[i]);
    await p.click("#etapa .btn"); await p.click(`[data-v="${o.hora}"]`); await p.waitForSelector(".papel");
  };
  const tira = async (p, i) => { await p.locator(".papel").nth(i || 0).dispatchEvent("click"); await p.waitForSelector("#revelacao:not([hidden])"); };

  try { await corpo({ abre, responde, tira }); } finally { srv.close(); }
}

const GRUPOS = [
 async ({ abre, responde, tira }) => {  // 1. caminho completo, sem checkout configurado
  const p = await abre();
  await responde(p); confere("seis papéis", await p.locator(".papel").count() === 6); await tira(p, 2);
  const or = await p.textContent("#or-texto");
  confere("oração com nomes", or.includes("Maria e João") && or.endsWith("Amém."), or);
  confere("título com o nome", (await p.textContent("#or-titulo")) === "A primeira oração de Helena");
  confere("sem aviso de saúde na família", await p.locator("#or-saude").isHidden());
  await p.click("#assinar"); confere("sem checkout, avisa que é teste", (await p.textContent("#erro-compra")).includes("Página em teste"));
  confere("fora do domínio, sem pixel nem contador", !p.fora.some(u => /facebook|mapadaalma/.test(u)), p.fora);
  const santo = await p.textContent("#re-nome");
  await p.reload(); confere("recarregou: oferece voltar ao mesmo santo", (await p.textContent("#comecar")).startsWith("Voltar para"));
  await p.click("#comecar"); confere("o santo não muda", (await p.textContent("#re-nome")) === santo);
  await p.goBack(); confere("botão voltar do celular vai ao início", await p.locator("#inicio").isVisible());
  await p.click("#comecar"); await p.waitForSelector("#revelacao:not([hidden])");
  await p.click("#refazer"); confere("outro sorteio começa vazio", (await p.textContent("#comecar")) === "Fazer o meu sorteio");
  confere("sem erro de script", !p.erros.length, p.erros);
 },
 async ({ abre, responde, tira }) => {  // 2. nome obrigatório, sem nomes de família, texto malicioso, saúde
  let p = await abre(); await p.click("#comecar"); await p.click('[data-v="saude"]'); await p.click('[data-v="perdas"]'); await p.waitForSelector("#f-nome"); await p.click("#etapa .btn");
  confere("nome é obrigatório", (await p.textContent("#erro")).length > 5);
  await p.goBack(); confere("voltar dentro do quiz", (await p.textContent("#etapa h2")).includes("2026"));
  p = await abre(); await responde(p, { intencao: "saude", ano: "perdas", nome: "<img src=x onerror=window.xss=1>", nomes: ["<b>Zé</b>"], hora: "21" }); await tira(p);
  confere("texto malicioso vira texto", !(await p.evaluate(() => window.xss)) && !(await p.locator("#revelacao img, #pl-itens li b").count()));
  confere("aviso de saúde aparece", await p.locator("#or-saude").isVisible());
  p = await abre(); await responde(p, { nomes: [] }); await tira(p); confere("sem nomes, a oração fala de quem ama", (await p.textContent("#or-texto")).includes("os de quem eu amo"));
 },
 async ({ abre, responde, tira }) => {  // 3. checkout: plano, rastreio e santo no link
  const CFGV = 'CFG.CHECKOUT_MENSAL="https://pay.kiwify.com.br/MMM";CFG.CHECKOUT_ANUAL="https://pay.kiwify.com.br/AAA";';
  let p = await abre(CFGV, "?utm_source=facebook&utm_content=e1"); await responde(p); await tira(p);
  confere("regra do mensal", (await p.textContent("#pl-regra")).includes("19,90 hoje e a cada mês"));
  await p.check("#pl-anual"); confere("regra do anual", (await p.textContent("#pl-regra")).includes("147 hoje e a cada 12 meses"));
  confere("economia certa", (await p.textContent("#planos")).includes("12,25") && (await p.textContent("#planos")).includes("91,80"));
  await p.click("#assinar"); await p.waitForURL(/kiwify/); let u = new URL(p.url());
  confere("checkout anual com origem e santo", u.pathname === "/AAA" && u.searchParams.get("utm_source") === "facebook" && u.searchParams.get("s1") && /^ano-[a-z0-9]{16}$/.test(u.searchParams.get("sck")), u.href);
  await p.goBack(); await p.waitForSelector("#comecar, #assinar"); confere("voltou do checkout e o santo continua", (await p.evaluate(() => JSON.parse(localStorage.getItem("ano_quiz_v1")).santo)) === u.searchParams.get("s1"));
  p = await abre(CFGV + 'CFG.SERVIDOR_PRONTO=true;CFG.API="http://localhost:1";'); await responde(p); await tira(p); await p.click("#assinar"); await p.waitForURL(/kiwify/, { timeout: 12000 });
  confere("servidor fora do ar não perde a venda", new URL(p.url()).pathname === "/MMM");
  p = await abre("CFG.VENDA_ABERTA=false;"); await responde(p); await tira(p); confere("venda pausada esconde o botão", await p.locator("#assinar").count() === 0); confere("pausada, sem erro", !p.erros.length, p.erros);
 },
 async ({ abre }) => {  // 4. os 24 santos em todas as intenções
  const p = await abre(); const prob = await p.evaluate(() => {
    const r = []; for (const i of INTENCOES) if (SANTOS.filter(s => s.intencoes.includes(i.id)).length !== 6) r.push(i.id);
    for (const s of SANTOS) { for (const k of ["nome", "quem", "hist", "tema", "ano", "pede", "manha", "gesto"]) if (!s[k] || /undefined|\s\s|["{}]/.test(s[k]) || (k !== "nome" && k !== "quem" && k !== "tema" && !/[.!?]$/.test(s[k]))) r.push(s.id + "." + k);
      if (new Date(2027, s.festa[1] - 1, s.festa[0]).getDate() !== s.festa[0]) r.push(s.id + ".festa"); if (!SIMB.s(s.sim).includes("<path")) r.push(s.id + ".sim");
      if (/garant|vai (conseguir|curar|receber)|milagre certo/i.test(JSON.stringify(s))) r.push(s.id + ".promessa"); }
    return r; });
  confere("textos dos santos", !prob.length, prob);
  const larg = []; for (const s of await p.evaluate(() => SANTOS.map(s => [s.id, s.intencoes[0]]))) {
    await p.evaluate(([id, it]) => localStorage.setItem("ano_quiz_v1", JSON.stringify({ intencao: it, ano: "tudo", nome: "Maximiliana Aparecida", nomes: ["Maria Eduarda", "João Guilherme", "Ana Clara"], hora: "18", etapa: 4, santo: id })), s);
    await p.reload(); await p.click("#comecar"); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth || /undefined|\{S\}|null/.test(document.getElementById("revelacao").innerText))) larg.push(s[0]); }
  confere("24 revelações sem estouro nem texto quebrado", !larg.length, larg); confere("sem erro nas 24", !p.erros.length, p.erros);

 },
 async ({ abre, responde, tira }) => {  // 5. o ano que vai passando, o sorteio e a privacidade
  let p;
  for (const [d, n, t] of [["2026-12-28T12:00", 5, "Os 40"], ["2027-02-10T12:00", 4, "Quaresma"], ["2027-06-01T12:00", 2, "Tempo Comum"]]) {
    p = await abre("", "", d); await responde(p); await tira(p); confere("fases em " + d, await p.locator("#fases li").count() === n && (await p.textContent("#fases li h3")).startsWith(t)); }
  const cont = await p.evaluate(() => { const c = {}; for (let i = 0; i < 6000; i++) { const s = ANO.embaralha([0, 1, 2, 3, 4, 5])[2]; c[s] = (c[s] || 0) + 1; } return Object.values(c); });
  confere("o sorteio é justo", cont.length === 6 && cont.every(x => x > 850 && x < 1150), cont);
  p = await abre(); await responde(p); await tira(p); await p.goBack(); confere("um toque em voltar sai da revelação", await p.locator("#quiz").isVisible());
  p = await abre("", "privacidade.html"); confere("privacidade abre", (await p.textContent("h1")).includes("privacidade") && !p.erros.length);
 }
];

(async () => {
  const b = await chromium.launch();
  await Promise.all(GRUPOS.map(g => grupo(b, g).catch(e => confere("grupo interrompido", false, e.message))));
  await b.close(); console.log(ok + " conferências ok, " + falhas + " falhas"); process.exit(falhas ? 1 : 0);
})();
