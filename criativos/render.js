// Gera as imagens e os vídeos.  Uso: node criativos/render.js [estaticos|videos] [id...]
//   k-...  → kit/kiwify/     s-...  → site/ (imagem do link compartilhado)     outros → kit/criativos/
// Os vídeos saem sem som: escolha a música na biblioteca do Meta.
const { chromium } = require("playwright"), path = require("path"), fs = require("fs"), os = require("os"), { execFileSync } = require("child_process");
const RAIZ = path.resolve(__dirname, ".."), FPS = 24, so = process.argv.slice(3), quer = id => !so.length || so.includes(id);
const pasta = id => { const d = path.join(RAIZ, id.startsWith("k-") ? "kit/kiwify" : id.startsWith("s-") ? "site" : "kit/criativos"); fs.mkdirSync(d, { recursive: true }); return d; };
async function abre(b, arq, w, h) { const p = await b.newPage({ viewport: { width: w, height: h } }); p.on("pageerror", e => { console.error(e.message); process.exitCode = 1; });
  await p.goto("file://" + path.join(__dirname, arq), { waitUntil: "networkidle" }); await p.evaluate(() => document.fonts.ready); return p; }
async function estaticos(b) {
  const p = await abre(b, "estaticos.html", 1240, 1400);
  for (const id of (await p.$$eval(".peca", e => e.map(x => x.id))).filter(quer)) {
    const s = path.join(pasta(id), id.replace(/^[ks]-/, "") + (id.startsWith("s-") ? ".jpg" : ".png"));
    await p.locator("#" + id).screenshot(id.startsWith("s-") ? { path: s, type: "jpeg", quality: 84 } : { path: s }); console.log("ok", path.relative(RAIZ, s));
  }
}
async function videos(b) {
  const p0 = await abre(b, "videos.html", 1080, 1920), lista = await p0.evaluate(() => Object.entries(VIDEOS).map(([id, v]) => [id, v.dur])); await p0.close();
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vid-")), fila = [];
  for (const [id, dur] of lista.filter(x => quer(x[0]))) { fs.mkdirSync(path.join(tmp, id)); for (let n = 0; n < dur * FPS; n++) fila.push([id, n]); }
  await Promise.all([...Array(Math.max(2, os.cpus().length))].map(async () => { const p = await abre(b, "videos.html", 1080, 1920); let q, atual;
    while ((q = fila.shift())) { const [id, n] = q; if (id !== atual) await p.evaluate(i => mostra(i), atual = id);
      await p.evaluate(([i, t]) => VIDEOS[i].f(t), [id, n / FPS]); await p.screenshot({ path: path.join(tmp, id, String(n).padStart(4, "0") + ".jpg"), type: "jpeg", quality: 95 }); } }));
  for (const [id, dur] of lista.filter(x => quer(x[0]))) {
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(tmp, id, "%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-movflags", "+faststart", path.join(pasta(id), id + ".mp4")]);
    console.log("ok", id, dur + "s"); }
  fs.rmSync(tmp, { recursive: true });
}
(async () => { const b = await chromium.launch(), m = process.argv[2]; if (m !== "videos") await estaticos(b); if (m !== "estaticos") await videos(b); await b.close(); })();
