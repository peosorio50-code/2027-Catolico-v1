/* Desenhos do site (linhas em currentColor, caixa 120×120) e a cena do cestinho. Não precisa editar. */
window.SIMB = (function () {
  const D = {
    lirio: '<path d="M60 112V58"/><path d="M60 58c-13-6-19-19-17-34 9 4 15 11 17 20 2-9 8-16 17-20 2 15-4 28-17 34z"/><path d="M60 44c-5-9-5-20 0-30 5 10 5 21 0 30z"/><path d="M60 92c-15 2-25-6-29-18 14-1 25 6 29 18zM60 102c13 0 21-7 24-17-12 0-21 6-24 17z"/>',
    rosa: '<circle cx="60" cy="40" r="25"/><path d="M60 29c8 0 13 5 13 11s-5 11-12 11-11-4-11-9 4-8 9-8 7 3 7 6"/><path d="M38 51c4 10 14 16 26 14M82 30c-5-9-17-15-28-12"/><path d="M60 65v47"/><path d="M60 88c-14 1-23-6-27-17 13-1 23 5 27 17zM60 99c13 0 21-6 25-16-12-1-21 5-25 16z"/>',
    coracao: '<path d="M60 100C34 82 18 66 18 47a20 20 0 0 1 42-10 20 20 0 0 1 42 10c0 19-16 35-42 53z"/><path d="M60 52v26M49 62h22"/>',
    coracaochama: '<path d="M60 108C38 93 24 79 24 63a18 18 0 0 1 36-9 18 18 0 0 1 36 9c0 16-14 30-36 45z"/><path d="M60 42c-9-7-11-16-4-28 1 6 5 7 8 1 8 11 6 21-4 27z"/><path d="M42 74l36 6"/>',
    livro: '<path d="M60 38c-10-8-26-10-40-8v60c14-2 30 0 40 8 10-8 26-10 40-8V30c-14-2-30 0-40 8z"/><path d="M60 38v60"/><path d="M60 10v18M53 16h14"/><path d="M30 46c7 0 13 1 19 4M30 60c7 0 13 1 19 4M90 46c-7 0-13 1-19 4M90 60c-7 0-13 1-19 4"/>',
    casa: '<path d="M18 58L60 26l42 32"/><path d="M28 51v53h64V51"/><path d="M51 104V80a9 9 0 0 1 18 0v24"/><path d="M60 6v14M54 11h12"/>',
    cruz: '<path d="M50 14h20v28h28v20H70v46H50V62H22V42h28z"/>',
    chama: '<path d="M60 12c14 20 28 33 28 55a28 28 0 0 1-56 0c0-13 8-23 14-31 2 10 7 14 12 14-5-14-3-26 2-38z"/><path d="M60 95c-9 0-14-6-14-14 0-7 6-12 10-18 8 6 18 11 18 19 0 7-5 13-14 13z"/>',
    espada: '<path d="M60 8l7 12v58H53V20z"/><path d="M38 78h44M60 78v26"/><circle cx="60" cy="109" r="5"/><path d="M60 22v46"/>',
    lampada: '<path d="M22 66h58c12 0 18-6 20-14-10-2-18 1-24 6H34c-8 0-13 3-12 8z"/><path d="M22 66c2 18 14 26 32 26s29-8 34-22"/><path d="M40 92h28l5 14H35z"/><path d="M102 44c-7-5-7-13 0-24 7 11 7 19 0 24z"/>',
    maos: '<path d="M57 104c-14-4-25-14-29-28l12-34c2-6 10-4 9 2l-5 22"/><path d="M63 104c14-4 25-14 29-28L80 42c-2-6-10-4-9 2l5 22"/><path d="M57 104V34c0-9-8-12-11-4M63 104V34c0-9 8-12 11-4"/><path d="M60 6v14M54 12h12"/>',
    terco: '<g fill="currentColor" stroke="none">' + (function () { let r = ""; for (let a = -245; a <= 65; a += 15.5) { const x = a * Math.PI / 180; r += '<circle cx="' + (60 + 38 * Math.cos(x)).toFixed(1) + '" cy="' + (42 + 32 * Math.sin(x)).toFixed(1) + '" r="3.6"/>'; } return r; })() + '<circle cx="60" cy="80" r="4.4"/></g><path d="M60 88v26M50 97h20"/>',
    pomba: '<path d="M14 72c18 3 31-5 40-18 8-12 20-18 34-16l14-8-5 15c2 24-14 42-40 46-15 2-32-5-43-19z"/><path d="M54 54c-6-16-19-25-37-25 4 16 15 25 31 30"/><circle cx="87" cy="41" r="2" fill="currentColor"/><path d="M42 96l-8 12M55 95l-4 14"/>',
    ostensorio: '<circle cx="60" cy="42" r="15"/><path d="M60 35v14M53 42h14"/><path d="M60 20V8M60 76V64M38 42H26M94 42H82M44 26l-8-8M84 66l-8-8M76 26l8-8M36 66l8-8"/><path d="M60 78v18M42 106h36M50 96h20l4 10H46z"/>',
    raios: '<circle cx="60" cy="26" r="11"/><path d="M60 40c-14 6-20 26-21 66M60 40c14 6 20 26 21 66"/><path d="M56 58L34 108M60 60l-6 48M64 58l22 50M60 60l6 48"/>',
    corrente: '<rect x="8" y="48" width="38" height="24" rx="12"/><rect x="74" y="48" width="38" height="24" rx="12"/><path d="M40 60h12M80 60H68"/><path d="M60 40V22M50 42L40 28M70 42l10-14M60 80v18M50 78L40 92M70 78l10 14"/>',
    chaves: '<circle cx="34" cy="28" r="14"/><path d="M44 38l48 60M80 83l10-8M88 93l10-8"/><circle cx="86" cy="28" r="14"/><path d="M76 38L28 98M40 83l-10-8M32 93l-10-8"/>',
    ferramenta: '<path d="M22 100V20l76 80z"/><path d="M38 84V58l25 26z"/><path d="M22 36h7M22 52h7M22 68h7M22 84h7"/>',
    sol: '<path d="M30 78a30 30 0 0 1 60 0"/><path d="M12 78h96M26 94h68M44 108h32"/><path d="M60 34V16M29 47L17 35M91 47l12-12"/>'
  };
  function s(nome, tam, traco) {
    return '<svg class="simb" width="' + (tam || 28) + '" height="' + (tam || 28) + '" viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="' + (traco || 5) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (D[nome] || D.cruz) + '</svg>';
  }

  // papelzinho dobrado (caixa 84×64)
  const PAPEL = '<path d="M7 24l66-8 5 38-66 9z" fill="#d9c08c"/><path d="M5 17l67-7 5 38-66 8z" fill="#fffaf0"/><path d="M5 17l67-7 1 9-67 8z" fill="#ecdab3"/><path d="M6 27l67-8" stroke="#cdb27a" stroke-width="1.5"/><path d="M77 48l-15 2 13-15z" fill="#e6d1a2"/><path d="M40 29l1.6 14M34.5 35.2l12.4-1.5" stroke="#C9A052" stroke-width="2.4" stroke-linecap="round" fill="none"/>';
  function papel() { return '<svg viewBox="0 0 84 66" aria-hidden="true">' + PAPEL + '</svg>'; }

  // o cesto: fundo (atrás dos papéis) e frente (na frente deles). Caixa 360×250
  const comId = (h, k) => h.replace(/\b(trama|somb)\b/g, '$1' + k);
  const TRAMA = '<defs><pattern id="trama" width="34" height="22" patternUnits="userSpaceOnUse"><rect width="34" height="22" fill="#7a4d22"/><rect x="0" y="1" width="18" height="9" rx="4.5" fill="#c98f4e"/><rect x="1" y="2" width="14" height="3" rx="1.5" fill="#e3b374"/><rect x="17" y="12" width="18" height="9" rx="4.5" fill="#b87c3c"/><rect x="18" y="13" width="14" height="3" rx="1.5" fill="#d9a562"/></pattern>'
    + '<linearGradient id="somb" x1="0" x2="1"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".35"/><stop offset=".45" stop-color="#3a1f08" stop-opacity="0"/><stop offset="1" stop-color="#2a1405" stop-opacity=".62"/></linearGradient></defs>';
  const FUNDO = '<path d="M62 96C70-10 290-10 298 96" fill="none" stroke="#7a4d22" stroke-width="15"/><path d="M62 96C70-10 290-10 298 96" fill="none" stroke="#c98f4e" stroke-width="9" stroke-dasharray="13 5"/>'
    + '<ellipse cx="180" cy="104" rx="150" ry="38" fill="#4a2b10"/><ellipse cx="180" cy="110" rx="136" ry="29" fill="#2f1a08"/>';
  const FRENTE = '<path d="M30 106c14 28 80 40 150 40s136-12 150-40l-28 116c-8 20-60 27-122 27S66 242 58 222z" fill="url(#trama)"/><path d="M30 106c14 28 80 40 150 40s136-12 150-40l-28 116c-8 20-60 27-122 27S66 242 58 222z" fill="url(#somb)"/>'
    + '<path d="M30 104c10 30 78 43 150 43s140-13 150-43" fill="none" stroke="#7a4d22" stroke-width="17" stroke-linecap="round"/><path d="M30 104c10 30 78 43 150 43s140-13 150-43" fill="none" stroke="#dba765" stroke-width="10" stroke-linecap="round" stroke-dasharray="17 7"/>';

  function cestoFundo() { return '<svg viewBox="0 0 360 250" aria-hidden="true">' + FUNDO + '</svg>'; }
  function cestoFrente() { return '<svg viewBox="0 0 360 250" aria-hidden="true">' + comId(TRAMA + FRENTE, '2') + '</svg>'; }

  function fogos(x, y, r, cor) {
    let h = '<g stroke="' + cor + '" stroke-linecap="round">';
    for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, k = i % 2 ? 1 : .68;
      h += '<path stroke-width="2.4" d="M' + (x + r * .3 * k * Math.cos(a)).toFixed(1) + ' ' + (y + r * .3 * k * Math.sin(a)).toFixed(1) + 'L' + (x + r * k * Math.cos(a)).toFixed(1) + ' ' + (y + r * k * Math.sin(a)).toFixed(1) + '"/>'; }
    return h + '</g>';
  }
  // a cena do topo: noite de Ano-Novo na janela, vela acesa e o cestinho sobre a toalha. O centro (460 a 940) aparece em qualquer celular
  function cena() {
    const pap = [[596, 214, -14], [650, 196, 8], [712, 200, -6], [766, 214, 13], [632, 238, 18], [690, 232, -10], [742, 242, 6]];
    return '<svg viewBox="0 0 1400 440" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Um cestinho com papéis dobrados sobre a mesa, uma vela acesa e fogos de Ano-Novo na janela">' + TRAMA
      + '<defs><linearGradient id="par" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1a40"/><stop offset="1" stop-color="#1c2f69"/></linearGradient>'
      + '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1230"/><stop offset="1" stop-color="#4a4f8f"/></linearGradient>'
      + '<radialGradient id="luz"><stop offset="0" stop-color="#ffd98a" stop-opacity=".75"/><stop offset=".4" stop-color="#f0a94a" stop-opacity=".26"/><stop offset="1" stop-color="#f0a94a" stop-opacity="0"/></radialGradient>'
      + '<linearGradient id="cera" x1="0" x2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#d9c39a"/></linearGradient><clipPath id="jan"><path d="M596 250V112a104 104 0 0 1 208 0v138z"/></clipPath></defs>'
      + '<rect width="1400" height="440" fill="url(#par)"/>'
      + '<path d="M582 262V112a118 118 0 0 1 236 0v150z" fill="#2c4183"/><g clip-path="url(#jan)"><rect x="590" y="0" width="220" height="260" fill="url(#ceu)"/>'
      + '<g class="fogo f1">' + fogos(646, 74, 36, "#ffdf95") + '</g><g class="fogo f2">' + fogos(752, 66, 34, "#ffb9a0") + '</g><g class="fogo f3">' + fogos(712, 34, 20, "#cfe0ff") + '</g>'
      + '<path d="M590 176q34-20 62-18 10-2 18-2v-30l12-15 12 15v28q60-14 116 16v100H590z" fill="#101b45"/><path d="M682 98v13M677 103h10" stroke="#101b45" stroke-width="3"/><g fill="#ffd98a"><rect x="679" y="132" width="6" height="9" rx="3"/><rect x="622" y="172" width="5" height="6"/><rect x="758" y="166" width="5" height="6"/><rect x="778" y="174" width="5" height="6"/></g></g>'
      + '<path d="M700 6v250M596 118h208" stroke="#2c4183" stroke-width="7"/><path d="M596 250V112a104 104 0 0 1 208 0v138" fill="none" stroke="#8fa0d8" stroke-opacity=".5" stroke-width="2"/>'
      + '<circle cx="516" cy="196" r="250" fill="url(#luz)" class="brilho"/>'
      + '<path d="M0 352C260 330 520 326 700 326s440 4 700 26v88H0z" fill="#F8F3EE"/><path d="M0 352C260 330 520 326 700 326s440 4 700 26v9C1140 341 880 337 700 337S260 341 0 361z" fill="#fff"/>'
      + '<ellipse cx="724" cy="402" rx="186" ry="20" fill="#c9b491" opacity=".55"/><ellipse cx="530" cy="396" rx="60" ry="11" fill="#c9b491" opacity=".55"/>'
      + '<path d="M468 380h98l-10 15q-39 9-78 0z" fill="#a87a35"/><ellipse cx="517" cy="380" rx="49" ry="9" fill="#dcb463"/><rect x="495" y="246" width="44" height="136" rx="5" fill="url(#cera)"/><path d="M495 258q8 26 12 0 6 38 12 0 8 18 20-4v-6a22 7 0 0 0-44 0z" fill="#fff"/><path d="M517 248v-12" stroke="#4a2b10" stroke-width="3"/>'
      + '<g class="fl"><path d="M517 240c-16-10-16-28 0-54 16 26 16 44 0 54z" fill="#f7a93b"/><path d="M517 238c-8-6-8-17 0-32 8 15 8 26 0 32z" fill="#fff4c9"/></g>'
      + '<g transform="translate(520 158)">' + FUNDO + '</g>'
      + pap.map(p => '<g transform="translate(' + (p[0] - 0) + ' ' + p[1] + ') rotate(' + p[2] + ' 42 33) scale(.98)">' + PAPEL + '</g>').join("")
      + '<g transform="translate(520 158)">' + FRENTE + '</g></svg>';
  }

  // santinho: a estampa em arco com o símbolo do santo
  function estampa(sim) {
    let r = ""; for (let i = 0; i < 40; i++) { const a = i * Math.PI / 20, k = i % 2 ? 92 : 80; r += '<path d="M' + (120 + 62 * Math.cos(a)).toFixed(1) + ' ' + (122 + 62 * Math.sin(a)).toFixed(1) + 'L' + (120 + k * Math.cos(a)).toFixed(1) + ' ' + (122 + k * Math.sin(a)).toFixed(1) + '"/>'; }
    return '<svg viewBox="0 0 240 232" aria-hidden="true"><defs><radialGradient id="nicho" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#35509f"/><stop offset="1" stop-color="#14245a"/></radialGradient></defs>'
      + '<path d="M8 228V120a112 112 0 0 1 224 0v108z" fill="#C9A052"/><path d="M15 222V120a105 105 0 0 1 210 0v102z" fill="url(#nicho)"/><path d="M21 216V120a99 99 0 0 1 198 0v96z" fill="none" stroke="#E9CF93" stroke-width="1.2"/>'
      + '<g stroke="#E9CF93" stroke-width="1.8" opacity=".75" stroke-linecap="round">' + r + '</g><circle cx="120" cy="122" r="58" fill="#fff6df"/><circle cx="120" cy="122" r="58" fill="none" stroke="#C9A052" stroke-width="3"/>'
      + '<g transform="translate(78 80) scale(.7)" fill="none" stroke="#8a6420" color="#8a6420" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">' + (D[sim] || D.cruz) + '</g></svg>';
  }
  return { s, papel, cestoFundo, cestoFrente, cena, estampa };
})();
