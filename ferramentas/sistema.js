/* O que a interface tem de próprio do SISTEMA DE JOGO: Mighty Blade, 3ª edição.
   O motor (interface.html) chama estas funções; cada mesa tem o seu sistema.js.
     cenaTopo(cena)            a frase da cena no topo (quando · local · clima)
     fichaHtml(f, cena)        a ficha no painel (f vem de sistema.py: ler_ficha)
     hudPartes(f)              os vitais resumidos no alto da cena (celular)
     lerRolagens(texto)        a saída do rolar.py -> rolagens
     NOMES_ROL, infoRolagem(r), pecasRolagem(r), classeDado(r, v, extra), formaDado(r, v), rotuloFace(r, v, extra),
     faceAleatoria(r, v, extra), resultadoRolagem(r)   como cada rolagem aparece e cai na mesa
   Ajudantes do motor: esc, attr, D (explicação do glossário), pontos, caixas, semPag. */

const SISTEMA = {
  mesa: "Mesa de Mighty Blade",
  campoTempo: "Dia e hora no jogo",
  rotuloTempo: "Quando",
  opcao1Solo: "se ajudar, uso uma Habilidade que gasta Mana",
  opcao2Solo: "se falhar, insisto de outro jeito",
  ocultarRotulo: "ocultar detalhes",
};

const semNada = t => !t || /^(nenhuma|não|nao|-|—)\b/i.test(t.trim());
const sinalN = n => (n >= 0 ? "+" + n : String(n));

/* ---------------- cena ---------------- */
function cenaTopo(cena) {
  return [cena[SISTEMA.campoTempo], cena["Local"], cena["Clima e luz"]]
    .filter(Boolean).map(s => s.split(";")[0]).join(" · ");
}

/* ---------------- ficha ---------------- */
function barra(atual, max, classe) {
  const pct = max > 0 ? Math.max(0, Math.min(100, Math.round(100 * atual / max))) : 0;
  return `<div class="barra ${classe}"><span style="width:${pct}%"></span></div>`;
}

/* arma: como se usa (o teste, o dano, FN e alcance) */
function dicaArma(a, f) {
  const atr = a["Atributo"] || "Força", forca = ((f.atributos || []).find(x => x.nome === "Força") || {}).valor;
  const fn = parseInt(a["FN"], 10);
  return [`Ataque: 2d6 + ${atr} contra a Defesa do alvo (a maior que ele puder usar: Bloqueio ou Esquiva). Acertou: dano ${a["Dano"] || "—"}${a["Tipo"] ? " " + a["Tipo"] : ""} (dano fixo, sem rolar). Dois 6 ou mais: dano em dobro.`,
    !isNaN(fn) && `FN ${fn} (Força Necessária)${forca != null ? (+forca >= fn ? ": sua Força dá conta." : `: sua Força (${forca}) é menor, você ataca como Inapto (1d6).`) : "."}`,
    a["Alcance"] && !/corpo/i.test(a["Alcance"]) && `Alcance ${a["Alcance"]}.`].filter(Boolean).join("\n");
}

function fichaHtml(f, cena) {
  const cab = Object.fromEntries(f.cabecalho);
  const pv = f.pv, pm = f.pm;
  const estados = [
    (f.por_um_fio || (pv && pv.atual <= 0)) && `<span class="estado grave"${D("Por um Fio")}>Por um Fio</span>`,
    f.inconsciente && `<span class="estado"${D("Inconsciente")}>Inconsciente</span>`,
    pm && pm.atual <= 0 && `<span class="estado"${D("Exaustão")}>Exausto (sem Mana)</span>`,
    ...(semNada(f.condicoes) ? [] : f.condicoes.split(/\s*[,;·]\s*/).filter(Boolean)
      .map(c => `<span class="estado cond"${D(c.replace(/\s*\(.*\)$/, ""))}>${esc(c)}</span>`)),
  ].filter(Boolean);
  const xp = f.xp != null ? `<div class="xp"${D("Experiência")}>${Array.from({ length: 10 }, (_, i) =>
    `<span class="${i < f.xp ? "on" : ""}"></span>`).join("")}<small>${f.xp}/10 XP</small></div>` : "";
  return `
    <h2>${esc(f.nome)}</h2>
    <div class="sub">${[
      cab["Raça"] && `<span${D(cab["Raça"]) || D("Raça")}>${esc(cab["Raça"])}</span>`,
      cab["Classe"] && `<span${D(cab["Classe"]) || D("Classe")}>${esc(cab["Classe"])}</span>`,
      cab["Nível"] && `<span${D("Nível")}>nível ${esc(cab["Nível"])}</span>`].filter(Boolean).join(" · ")}</div>
    ${cab["Motivação"] ? `<div class="sub motivo"${D("Motivação")}>“${esc(cab["Motivação"])}”</div>` : ""}
    ${xp}

    <div class="bloco"><h3>Cena</h3><div class="cena-card">
      ${cena[SISTEMA.campoTempo] ? `<div><b>${SISTEMA.rotuloTempo}:</b> ${esc(cena[SISTEMA.campoTempo])}</div>` : ""}
      ${cena["Local"] ? `<div><b>Local:</b> ${esc(cena["Local"])}</div>` : ""}
      ${cena["Clima e luz"] ? `<div><b>Clima e luz:</b> ${esc(cena["Clima e luz"])}</div>` : ""}
    </div></div>

    <div class="bloco"><h3>Vitais</h3>
      ${estados.length ? `<div class="estados">${estados.join("")}</div>` : ""}
      ${pv ? `<div class="vital" data-k="pv" data-v="${pv.atual}/${pv.max}"${D("Pontos de Vida")}><div class="trilha"><span class="rot">Pontos de Vida</span>
        <span class="num">${pv.atual} de ${pv.max}</span></div>${barra(pv.atual, pv.max, "pv")}</div>` : ""}
      ${pm ? `<div class="vital" data-k="pm" data-v="${pm.atual}/${pm.max}"${D("Pontos de Mana")}><div class="trilha"><span class="rot">Pontos de Mana</span>
        <span class="num">${pm.atual} de ${pm.max}</span></div>${barra(pm.atual, pm.max, "pm")}</div>` : ""}
      <div class="defesas">${[
        f.bloqueio != null && `<div class="def" data-k="bloq" data-v="${f.bloqueio}"${D("Bloqueio")}><small>Bloqueio</small><b>${f.bloqueio}</b></div>`,
        f.esquiva != null && `<div class="def" data-k="esq" data-v="${f.esquiva}"${D("Esquiva")}><small>Esquiva</small><b>${f.esquiva}</b></div>`,
        f.determinacao != null && `<div class="def" data-k="det" data-v="${f.determinacao}"${D("Determinação")}><small>Determinação</small><b>${f.determinacao}</b></div>`,
      ].filter(Boolean).join("")}</div>
      <div class="derivados">${[
        f.deslocamento && `<span${D("Deslocamento")}>Deslocamento <b>${esc(f.deslocamento)}</b></span>`,
        f.iniciativa && `<span${D("Iniciativa")}>Iniciativa <b>${esc(f.iniciativa)}</b></span>`,
        f.carga && `<span${D("Carga")}>Carga <b>${esc(f.carga)}</b></span>`,
        f.moedas && `<span${D("Moedas")}>Moedas <b>${esc(f.moedas)}</b></span>`].filter(Boolean).join("")}</div>
    </div>

    ${(f.atributos || []).length ? `<div class="bloco"><h3${D("Atributos")}>Atributos</h3>
      <div class="caracs">${f.atributos.map(x => `<div class="caracq" data-k="a:${x.nome}" data-v="${x.valor}"${D(x.nome)}>
        <span class="n">${esc(x.nome)}</span><b>${x.valor}</b><small>2d6${sinalN(x.valor)}</small></div>`).join("")}</div>
      <div class="dica-frac">teste: 2d6 + Atributo (inapto: 1d6) · dois 6 = crítico</div></div>` : ""}

    ${(f.ataques || []).length ? `<div class="bloco"><h3${D("Ataque")}>Ataques</h3>${f.ataques.map(a =>
      `<div class="arma" data-k="arma:${attr(a["Arma"] || "")}" data-v="${attr(Object.values(a).join("|"))}">
        <div><b${D(a["Arma"] || "", dicaArma(a, f))}>${esc(a["Arma"] || "")}</b> <span class="suave">${esc(a["Atributo"] || "")}</span></div>
        <div class="suave">${[a["Dano"] && `dano <b class="dano">${esc(a["Dano"])}</b>${a["Tipo"] ? " " + esc(a["Tipo"]) : ""}`,
          a["FN"] && a["FN"] !== "—" && `FN ${esc(a["FN"])}`, a["Alcance"] && esc(a["Alcance"])].filter(Boolean).join(" · ")}</div></div>`).join("")}
      <div class="dica-frac"${D("Sucesso crítico")}>acerto crítico (dois 6) = dano em dobro</div></div>` : ""}

    ${(f.habilidades || []).length ? `<div class="bloco ${ocultarZeros ? "oculta-zero" : ""}" id="blocoHab"><h3${D("Habilidades")}>Habilidades
      <span class="alternar" id="altZeros">${ocultarZeros ? "mostrar detalhes" : SISTEMA.ocultarRotulo}</span></h3>
      ${f.habilidades.map(h => {
        const nome = h["Habilidade"] || Object.values(h)[0] || "";
        const custo = [h["Tipo"], h["Dificuldade"] && h["Dificuldade"] !== "—" && `dif. ${h["Dificuldade"]}`,
          h["Mana"] && h["Mana"] !== "—" && `${h["Mana"]} PM`].filter(Boolean).join(" · ");
        return `<div class="hab" data-k="h:${attr(nome)}" data-v="${attr(custo)}"${L(nome, "", h["Efeito"] || "")}>
          <div><b>${esc(nome)}</b> <span class="suave">${esc(custo)}</span></div>
          ${h["Efeito"] ? `<div class="efeito zero">${esc(h["Efeito"])}</div>` : ""}</div>`;
      }).join("")}</div>` : ""}

    ${Object.entries(f.extras || {}).map(([k, v]) => `<div class="bloco"><details><summary${D(k)}>${esc(k)}</summary><div class="txt">${esc(v)}</div></details></div>`).join("")}
  `;
}

/* vitais resumidos no alto da cena (celular): [classe, html, valor que, se mudar, pisca] */
function hudPartes(f) {
  const pv = f.pv, pm = f.pm;
  return [
    pv && ["h-pv" + (pv.atual < pv.max ? " h-ferido" : ""), `PV <b>${pv.atual}</b>/${pv.max}`, pv.atual],
    pm && ["h-pm", `PM <b>${pm.atual}</b>/${pm.max}`, pm.atual],
    f.bloqueio != null && ["h-def", `Def <b>${Math.max(f.bloqueio, f.esquiva || 0)}</b>`, f.bloqueio],
    (f.por_um_fio || (pv && pv.atual <= 0)) && ["h-estado h-ferido", "<b>Por um Fio</b>", "fio"],
    !semNada(f.condicoes) && ["h-estado", `<b>${esc(f.condicoes)}</b>`, f.condicoes],
  ];
}

/* ---------------- dados: lê a saída do rolar.py (Nd6 + Atributo) ---------------- */
const CAB_ROL = /^(TESTE|ATAQUE|CONFRONTO|INICIATIVA|ROLAGEM)\b\s*(.*)$/;

function lerRolagens(texto) {
  const rols = []; let r = null;
  for (const bruta of texto.replace(/\r/g, "").split("\n")) {
    const l = bruta.trim().replace(/^🎲\s*/, ""); let m;
    if ((m = l.match(CAB_ROL))) {
      const partes = m[2].split(/\s+—\s+/);
      r = { tipo: m[1], cab: (partes[0] || "").trim(), motivo: partes.slice(1).join(" — ").trim(), dados: [], lados: [],
            lados2: [], fixo: null, total: null, res: "", avisos: [], grupos: [], dif: null, defesa: null, inapto: / \(inapto\)/.test(m[2]) };
      let x;
      if ((x = r.cab.match(/dificuldade (\d+)/))) r.dif = +x[1];
      if ((x = r.cab.match(/Defesa (\d+)/))) r.defesa = +x[1];
      rols.push(r); continue;
    }
    if (!r) continue;
    if ((m = l.match(/^Dados:\s*(\[[\d,\s]*\])/))) r.dados = JSON.parse(m[1]);
    else if ((m = l.match(/^Soma:\s*(\d+)\s*([+-]\d+)\s*=\s*(-?\d+)/))) { r.fixo = +m[2]; r.total = +m[3]; }
    else if (r.tipo === "CONFRONTO" && (m = l.match(/^(.+?):\s*(\[[\d,\s]*\])\s*([+-]\d+)\s*=\s*(-?\d+)/)))
      r.grupos.push({ rot: m[1], vals: JSON.parse(m[2]), fixo: +m[3], total: +m[4] });
    else if ((m = l.match(/^Desempate:\s*(.+)$/))) r.avisos.push("desempate: " + m[1]);
    else if ((m = l.match(/^(-?)(\d+)d(\d+):\s*(\[[\d,\s]*\])$/))) r.grupos.push({ rot: `${m[1]}${m[2]}d${m[3]}`, vals: JSON.parse(m[4]), lados: +m[3] });
    else if ((m = l.match(/^Aviso:\s*(.*)$/))) r.avisos.push(m[1]);
    else if ((m = l.match(/^=>\s*(.*)$/))) r.res = m[1];
  }
  return rols.filter(x => x.res || x.dados.length || x.grupos.length);
}

const NOMES_ROL = { TESTE: "Teste", ATAQUE: "Ataque", CONFRONTO: "Confronto", INICIATIVA: "Iniciativa", ROLAGEM: "Rolagem" };

function infoRolagem(r) {
  if (r.tipo === "TESTE") return [r.cab.replace(/ · dificuldade.*$/, ""), r.dif != null && `passa com ${r.dif} ou mais`, ...r.avisos];
  if (r.tipo === "ATAQUE") return [r.cab.replace(/ · contra.*$/, ""), r.defesa != null && `acerta com ${r.defesa} ou mais`, ...r.avisos];
  if (r.tipo === "CONFRONTO") return [r.cab, "maior vence; empate: Atributo mais alto", ...r.avisos];
  if (r.tipo === "INICIATIVA") return ["2d6 + Agilidade ou Inteligência"];
  return [r.cab];
}

function pecasRolagem(r) {
  const p = [];
  if (r.tipo === "CONFRONTO") {
    r.grupos.forEach((g, i) => {
      if (i) p.push({ quebra: true });
      p.push({ sep: g.rot, rotulo: true });
      g.vals.forEach(n => p.push({ v: { k: "d", n, lados: 6, lado: i } }));
      p.push({ sep: `${g.fixo >= 0 ? "+" : "−"} ${Math.abs(g.fixo)} = ${g.total}` });
    });
    return p;
  }
  r.dados.forEach(n => p.push({ v: { k: "d", n, lados: 6 } }));
  // falha automática (duas causas de inaptidão): nenhum dado rola; mostra um dado riscado
  if (!r.dados.length && !r.grupos.length) p.push({ v: { k: "d", n: "✖", lados: 6 } });
  if (r.fixo != null) p.push({ sep: `${r.fixo >= 0 ? "+" : "−"} ${Math.abs(r.fixo)} = ${r.total}` });
  for (const g of r.grupos) {
    p.push({ sep: g.rot });
    g.vals.forEach(n => p.push({ v: { k: "d", n, lados: g.lados || 6 } }));
  }
  return p;
}

function nivelRol(r) {
  const t = r.res || "";
  if (/CRÍTIC[OA]/.test(t) && /FALHA/.test(t)) return "desastre";
  if (/CRÍTICO/.test(t)) return "critico";
  if (/^(SUCESSO|ACERTOU|VENCE)/.test(t)) return "sucesso";
  if (/^(FALHA|ERROU|NINGUÉM)/.test(t)) return "fracasso";
  return "neutro";
}
function classeDado(r, v) {
  if (!v || typeof v !== "object") return "neutro";
  const forma = `lados${[3, 4, 6, 8, 10, 12, 20].includes(v.lados) ? v.lados : "x"}`;
  if (r.tipo === "ROLAGEM" || r.tipo === "INICIATIVA") return `${forma} neutro`;
  if (r.tipo === "CONFRONTO") return `${forma} ${v.lado ? "rival" : "neutro"}${v.n === 6 ? " seis" : ""}`;
  const n = nivelRol(r);
  if (n === "desastre") return `${forma} um`;
  if (n === "critico") return `${forma} ${v.n === 6 ? "suc dez" : "suc"}`;
  return `${forma} ${n === "sucesso" ? "suc" : n === "fracasso" ? "falhou" : "neutro"}`;
}
function formaDado(r, v) {
  if (!v || typeof v !== "object") return "";
  return `lados${[3, 4, 6, 8, 10, 12, 20].includes(v.lados) ? v.lados : "x"}`;
}
function rotuloFace(r, v) { return v && typeof v === "object" ? String(v.n) : String(v); }
function faceAleatoria(r, v) { return String(1 + Math.floor(Math.random() * ((v && v.lados) || 6))); }

function resultadoRolagem(r) {
  const t = r.res || "";
  let m;
  if (r.tipo === "ROLAGEM") return { cls: "neutro", txt: `= ${t}`, sub: "" };
  if (r.tipo === "INICIATIVA") return { cls: "neutro", txt: t.replace("INICIATIVA", "Iniciativa"), sub: "maior age primeiro; vale o combate inteiro" };
  if (r.tipo === "CONFRONTO") {
    if ((m = t.match(/^VENCE (.+?) \((.*)\)$/))) return { cls: "sucesso", txt: `Vence ${m[1]}`, sub: m[2] };
    return { cls: "falha", txt: "Ninguém vence", sub: (t.match(/\((.*)\)/) || [])[1] || "" };
  }
  if (/^FALHA CRÍTICA/.test(t)) return { cls: "critica", txt: "Falha crítica!", sub: "todos os dados em 1: falha desastrosa (p. 32)" };
  if (/^FALHA AUTOMÁTICA|^ERROU \(falha/.test(t)) return { cls: "critica", txt: "Falha automática", sub: "duas causas de inaptidão (p. 31)" };
  if ((m = t.match(/^ACERTO CRÍTICO \((.*)\)/))) return { cls: "sucesso brilho", txt: "Acerto crítico!", sub: m[1] };
  if (/^SUCESSO CRÍTICO/.test(t)) return { cls: "sucesso brilho", txt: "Sucesso crítico!", sub: "dois 6: resultado impressionante" };
  if ((m = t.match(/^ACERTOU \((.*)\)/))) return { cls: "sucesso", txt: "Acertou", sub: m[1] };
  if ((m = t.match(/^ERROU \((.*)\)/))) return { cls: "falha", txt: "Errou", sub: m[1] };
  if ((m = t.match(/^SUCESSO \((.*)\)/))) return { cls: "sucesso", txt: "Sucesso", sub: m[1] };
  if ((m = t.match(/^FALHA \((.*)\)/))) return { cls: "falha", txt: "Falha", sub: m[1] };
  if ((m = t.match(/^TOTAL (\d+)/))) return { cls: "neutro", txt: `Total ${m[1]}`, sub: "" };
  return { cls: "neutro", txt: t, sub: "" };
}
