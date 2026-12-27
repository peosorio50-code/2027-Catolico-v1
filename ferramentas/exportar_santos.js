// Copia os 24 santos do site (site/santos.js) para o servidor (servidor/santo_ano_santos.json). Rode depois de mexer nos textos: node ferramentas/exportar_santos.js
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
global.window = {};
require(path.join(R, "site", "santos.js"));
const { SANTOS, INTENCOES, ANOS, HORAS } = window, destino = path.join(R, "servidor", "santo_ano_santos.json");
const texto = JSON.stringify({ santos: SANTOS, intencoes: INTENCOES, anos: ANOS, horas: HORAS }, null, 1) + "\n";
if (process.argv[2] === "--confere") process.exit(fs.existsSync(destino) && fs.readFileSync(destino, "utf8") === texto ? 0 : 1);
fs.writeFileSync(destino, texto); console.log(SANTOS.length + " santos exportados");
