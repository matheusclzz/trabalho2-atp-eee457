// Relatorio do Trabalho 2 (.docx), no formato do relatorio do T1 (A4, margens de 2 cm, Arial 11).
// Todos os numeros vem dos CSV de 13_Trabalho2_resolucao (gerados pelos scripts Python).
// Uso: NODE_PATH=<pasta com node_modules/docx> node relatorio_t2.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  WidthType, BorderStyle, ShadingType, Footer, PageNumber, PageBreak, LevelFormat,
} = require("docx");

const RAIZ = path.resolve(__dirname, "..");
const SAIDA = path.join(RAIZ, "Trabalho2_Desempenho_LT500_Pocos_Itajuba.docx");

// ---------- dados ----------
function lerCSV(nome) {
  const linhas = fs.readFileSync(path.join(RAIZ, nome), "utf8").replace(/^﻿/, "").trim().split(/\r?\n/);
  const cab = linhas[0].split(",");
  return linhas.slice(1).map((l) => {
    const v = l.split(","), o = {};
    cab.forEach((c, i) => { const x = v[i]; o[c] = x !== "" && !isNaN(Number(x)) ? Number(x) : x; });
    return o;
  });
}
const sil = lerCSV("sil_cenarios.csv");
const eqv = lerCSV("equivalentes.csv");
const vlcc = lerCSV("validacao_lcc.csv");
const reg = lerCSV("regime.csv");
const trans = lerCSV("transitorios.csv");
const cr = lerCSV("criterios_regime.csv");
const ar = lerCSV("areas.csv");
const z0 = lerCSV("sens_z0.csv");
const osc = lerCSV("oscilacao_vencedor.csv");
const vssj = lerCSV("validacao_montador_ssj.csv");
const vadr = lerCSV("validacao_atpdraw.csv");
const carga = lerCSV("carga_atp.csv");
const sberg = lerCSV("sens_bergeron.csv");

const f = (x, d = 2) => Number(x).toFixed(d).replace(".", ",").replace(/^-/, "−");
const fi = (x) => Math.round(Number(x)).toLocaleString("pt-BR").replace(/\./g, "\u00A0");
const nomeCen = (c) => c === "atual" ? "Atual 3×Rail" : c.replace("_", " 6×").replace(/^(CST4|CSH2) 6×/, "$1 4×").replace(/^(CSH6|CSH7) 6×/, "$1 6×");
const mn = (a) => Math.min(...a), mx = (a) => Math.max(...a);
const faixa = (a, d = 2) => (f(mn(a), d) === f(mx(a), d) ? f(mn(a), d)
  : mn(a) < 0 ? `${f(mn(a), d)} a ${f(mx(a), d)}` : `${f(mn(a), d)}–${f(mx(a), d)}`);
const CFGS = ["CST4", "CSH2", "CSH6", "CSH7"];
const crOf = (c) => cr.find((r) => r.cenario === c);
const trOf = (c, eq = "sem_linha_PRINCIPAL") => trans.find((r) => r.cenario === c && r.eq === eq);
const arOf = (c) => ar.find((r) => r.cenario === c);
const silAtual = sil.find((r) => r.config.startsWith("STB65"));
const VENC = "CSH6_Bluejay", RIVAL = "CSH7_Bluejay";
const candCr = cr.filter((r) => r.candidato === "True" || r.candidato === true);
const parS = (n) => (n === 1 ? "um par" : `${n} pares`);
const cfgPocosCSV = CFGS.filter((c) => candCr.filter((r) => r.config === c).some((r) => trOf(r.cenario, "com_linha_CSV").e_pior_lado === "Pocos"));

// ---------- estilo ----------
const W = 9638; // largura util (A4 - 2 x 2 cm)
const FONT = "Arial";
const borda = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const bordas = { top: borda, bottom: borda, left: borda, right: borda };
let nTab = 0, nFig = 0;

const P = (txt, o = {}) => new Paragraph({
  spacing: { after: 120, line: 276 }, alignment: o.align || AlignmentType.JUSTIFIED,
  children: (Array.isArray(txt) ? txt : [txt]).map((t) => typeof t === "string" ? new TextRun(t) : t),
});
const B = (t) => new TextRun({ text: t, bold: true });
const I = (t) => new TextRun({ text: t, italics: true });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const item = (txt) => new Paragraph({
  numbering: { reference: "bul", level: 0 }, spacing: { after: 60, line: 276 }, alignment: AlignmentType.JUSTIFIED,
  children: (Array.isArray(txt) ? txt : [txt]).map((t) => typeof t === "string" ? new TextRun(t) : t),
});
const legenda = (tipo, txt) => new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 }, keepLines: true,
  children: [new TextRun({ text: `${tipo} ${tipo === "Tabela" ? ++nTab : ++nFig}. `, bold: true, size: 19 }),
    new TextRun({ text: txt, size: 19 })],
});

function tabela(cab, linhas, larg, o = {}) {
  const tot = larg.reduce((a, b) => a + b, 0);
  const cw = larg.map((x) => Math.round((x * W) / tot));
  cw[cw.length - 1] += W - cw.reduce((a, b) => a + b, 0);
  const cel = (t, j, head, dest) => new TableCell({
    borders: bordas, width: { size: cw[j], type: WidthType.DXA },
    shading: head ? { fill: "D9E2F3", type: ShadingType.CLEAR, color: "auto" } : dest ? { fill: "E2F0D9", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 70, right: 70 },
    children: [new Paragraph({ keepNext: true, keepLines: true, alignment: j === 0 && !head ? AlignmentType.LEFT : AlignmentType.CENTER,
      children: [new TextRun({ text: String(t), bold: head || dest, size: o.size || 18 })] })],
  });
  return new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: cw,
    rows: [new TableRow({ tableHeader: true, children: cab.map((t, j) => cel(t, j, true)) }),
      ...linhas.map((l) => new TableRow({ cantSplit: true, children: l.cells.map((t, j) => cel(t, j, false, l.dest)) }))],
  });
}
const L = (cells, dest = false) => ({ cells, dest });

function figura(arq, larguraCm = 16.5) {
  const buf = fs.readFileSync(path.join(RAIZ, arq));
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const px = (larguraCm / 2.54) * 96;
  return new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 0 },
    children: [new ImageRun({ type: "png", data: buf, transformation: { width: px, height: (px * h) / w },
      altText: { title: arq, description: arq, name: arq } })] });
}

// ---------- conteudo ----------
const C = [];

// Capa
C.push(new Paragraph({ spacing: { before: 2600 } }));
C.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
  children: [new TextRun({ text: "Trabalho 2 — Desempenho em regime e transitório de um circuito de 500 kV", bold: true, size: 40 })] }));
C.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 },
  children: [new TextRun({ text: "LT Poços de Caldas (barra 102) – Itajubá (barra 1503), 140 km, sistema-teste STB-65: escolha de um circuito de potência natural elevada por análise multicritério", size: 26 })] }));
for (const t of ["EEE457 — Transmissão de Energia Elétrica — 2026/2", "Escola Politécnica — UFRJ", "Prof. Antonio Carlos Siqueira de Lima",
  "Grupo: [nome 1], [nome 2], [nome 3]", "Rio de Janeiro, dezembro de 2026"])
  C.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 }, children: [new TextRun({ text: t, size: 24 })] }));
C.push(new Paragraph({ children: [new PageBreak()] }));

// 1. Objetivo
C.push(H1("1. Objetivo"));
C.push(P(["O circuito do grupo é a LT 500 kV Poços de Caldas (102) – Itajubá (1503) do STB-65, circuito simples de 140 km. O enunciado pede: calcular a potência natural (SIL) do circuito; usar esse valor para escolher circuitos de potência natural elevada; implementar no ATPDraw só o circuito, com tensão atrás de impedância (equivalentes de sequência positiva e zero) nos dois terminais; e avaliar seis critérios: ",
  I("(a)"), " ampacidade em regime, ", I("(b)"), " perfil de tensão, ", I("(c)"), " perdas, ", I("(d)"), " potência máxima, ", I("(e)"),
  " sobretensão de energização e ", I("(f)"), " sobretensão de energização com uma fase em curto. Em (e) e (f), a linha é energizada pelos dois terminais. O resultado final é o cenário de maior área no polígono (radar) dos critérios, como no exemplo do professor."]));
C.push(P(["A SIL da linha atual define o conjunto de candidatos. Foram avaliadas ", B("19 alternativas"),
  " de potência natural elevada, todas em circuito simples (quatro torres da EPE, de 3 a 8 cabos cada). O vencedor é a ",
  B(`500CSH6 com 6×Bluejay (SIL ${fi(crOf(VENC).SIL_MW)} MW)`), "."]));

// 2. SIL e candidatos
C.push(H1("2. Potência natural e escolha dos candidatos"));
C.push(P([`Com os parâmetros por km da LT 102–1503 no STB-65 (r₁ = ${f(silAtual.r1, 5)} Ω/km, x₁ = ${f(silAtual.x1, 5)} Ω/km, b₁ = ${f(silAtual.b1, 5)} µS/km), Zc = √(x₁/b₁) = ${f(silAtual.Zc, 1)} Ω e `,
  B(`SIL = V²/Zc = ${f(silAtual.Pn_MW, 1)} MW`), ". É a mesma rotina do professor (sil_ckt.py)."]));
const linhasSil = [];
const desc = { "500CSH1": "simples, horizontal, 4 sub.", "500CSH2": "simples, horizontal, 4 sub.", "500CST4": "simples, triangular, 4 sub.",
  "500CDV4": "duplo vertical, 4 sub.", "500CSH6": "simples, horizontal, 6 sub.", "500CSH7": "simples, horizontal, 6 sub." };
for (const c of ["500CSH1", "500CSH2", "500CST4", "500CDV4", "500CSH6", "500CSH7"]) {
  const g = sil.filter((r) => r.config === c);
  const cand = ["500CSH2", "500CST4", "500CSH6", "500CSH7"].includes(c);
  linhasSil.push(L([c, desc[c], g.length, faixa(g.map((r) => r.Pn_MW), 0), faixa(g.map((r) => r["Pn/Pn_atual"]), 2),
    cand ? "sim" : c === "500CSH1" ? "não (SIL baixa)" : "não (circuito duplo)"], cand));
}
C.push(tabela(["Configuração", "Torre", "Cabos (Desafio2)", "SIL (MW)", "SIL / SIL atual", "Candidata"], linhasSil, [16, 26, 12, 14, 14, 18]));
C.push(legenda("Tabela", "SIL das configurações de 500 kV da EPE (tabelas data/Desafio2 do GitHub da disciplina) comparada à da linha atual."));
C.push(P("Critério de escolha: são candidatas as configurações de circuito simples com SIL de pelo menos 1,3 vez a da linha atual. A 500CSH1 eleva a SIL em só 10 % e não é de potência natural elevada. A 500CDV4 tem SIL alta, mas é de circuito duplo, e o circuito do grupo é simples. Todos os cabos de cada configuração candidata entram no radar, o que dá 19 cenários. Na escolha das alternativas, seguimos o raciocínio do notebook do professor (aulas de 27/10): partir da configuração original e testar alternativas de potência natural elevada da EPE."));

// 3. Modelagem
C.push(H1("3. Modelagem"));
C.push(H2("3.1 Equivalentes de Thévenin dos terminais"));
C.push(P(["Seguimos o método do exemplo do professor (Energização da LT 500 kV São Simão–Jaguara): equivalentes de 60 Hz da rede ", B("sem cargas e sem a própria linha"),
  ". Partimos da matriz nodal trifásica do GitHub (stb65_Yn_60Hz_semcargas.mat). A parte série da LT 102–1503 foi retirada de forma exata, pelo bloco Y[102,1503]; a 102–1503 é o único circuito entre as duas barras. A parte em derivação foi retirada pelo modelo π exato, com a susceptância da geometria real da torre (LINE CONSTANTS do ATP). Z₁ e Z₀ saem do bloco 3×3 de inv(Yn) em componentes simétricas, com a mesma rotina do professor (zcc_60hz.py)."]));
const vs = eqv.filter((r) => r.caso === "validacao_sem_L020");
const prof = { 370: [0.8436, 30.964, 1.3976, 26.365], 325: [1.9128, 60.756, 5.0003, 60.022] };
C.push(tabela(["Barra", "R₁ (Ω)", "X₁ (Ω)", "R₀ (Ω)", "X₀ (Ω)", "Professor (R₁ / X₁ / R₀ / X₀)"],
  vs.map((r) => L([r.barra === 370 ? "São Simão (370)" : "Jaguara (325)", f(r.R1_ohm, 3), f(r.X1_ohm, 3), f(r.R0_ohm, 3), f(r.X0_ohm, 3),
    prof[r.barra].map((x) => f(x, 3)).join(" / ")])), [18, 11, 11, 11, 11, 30]));
C.push(legenda("Tabela", "Validação do método: equivalentes de São Simão e Jaguara sem a LT São Simão–Jaguara, contra a Tabela 1 do exemplo do professor. X₁ e X₀ ficam a até 0,4 %."));
const eqRow = (caso, b) => eqv.find((r) => r.caso === caso && r.barra === b);
const linhasEq = [];
for (const [caso, nome] of [["sem_linha_PRINCIPAL", "Sem a linha (principal)"], ["com_linha_CSV", "CSV do GitHub (sensibilidade)"]])
  for (const b of [102, 1503]) {
    const r = eqRow(caso, b);
    linhasEq.push(L([nome, b === 102 ? "Poços de Caldas" : "Itajubá", `${f(r.R1_ohm, 3)} + j${f(r.X1_ohm, 3)}`, `${f(r.R0_ohm, 3)} + j${f(r.X0_ohm, 3)}`,
      f(r.L1_mH, 2), f(r.L0_mH, 2), fi(r.Scc3f_MVA)], caso === "sem_linha_PRINCIPAL"));
  }
C.push(tabela(["Equivalente", "Barra", "Z₁ (Ω)", "Z₀ (Ω)", "L₁ (mH)", "L₀ (mH)", "Scc 3φ (MVA)"], linhasEq, [20, 14, 18, 18, 10, 10, 10]));
C.push(legenda("Tabela", "Equivalentes usados no LINERL3S (comprimento 1 m). O caso sem a linha reproduz o método do professor. O CSV do GitHub inclui a própria linha na rede e serve de sensibilidade."));
C.push(P(`Itajubá é a barra mais fraca (${fi(eqRow("sem_linha_PRINCIPAL", 1503).Scc3f_MVA)} MVA contra ${fi(eqRow("sem_linha_PRINCIPAL", 102).Scc3f_MVA)} MVA em Poços), então tende a ser o lado mais severo nas energizações. Com a linha na rede (CSV), as duas barras parecem mais fortes porque cada uma enxerga a outra pela própria linha. Para estudar a energização dessa linha, esse equivalente é otimista.`));

C.push(H2("3.2 Linhas candidatas"));
C.push(P("As geometrias vêm das figuras da nota EPE-DEE-NT-012/2018-rev1. A convenção é a mesma do Trabalho 1: para-raios na altura média da estrutura, fases pelas cotas da figura, flecha normal média dos condutores, para-raios com 80 % dessa flecha, um OPGW e um cabo de aço EHS. Diâmetro e alma de aço de cada cabo vêm de condutores-caa.csv. Em cada cenário, a resistência do subcondutor foi calibrada para que o r₁ calculado pelo ATP (60 Hz, efeito pelicular) reproduza o r₁ da tabela do Desafio2. Esse é o mesmo r₁ usado no cálculo das perdas."));
C.push(tabela(["Config.", "Fases (x; altura na torre)", "Para-raios", "Feixe", "Estrutura / flecha"], [
  L(["CSH2", "−11,65 / 0 / +11,65 m; 9,98 m abaixo do PR", "±10,78 m", "quadrado, s = 1,2 m", "47,9 m / 23,25 m"]),
  L(["CST4", "A, C: ±7,5 m, 12,04 m abaixo; B: 0, 4,54 m abaixo", "±6,2 m", "quadrado, s = 0,95 m", "48,95 m / 23,25 m"]),
  L(["CSH6", "−6,5 / 0 / +6,5 m; 9 m abaixo do PR", "±15 m", "hexágono, s = 0,635 m", "26/7: 41,05 / 19,4 m; 45/7: 44,2 / 22,7 m"]),
  L(["CSH7", "−6,5 / 0 / +6,5 m; 9 m abaixo do PR", "±15 m", "hexágonos da Fig. 4-21", "45,8 m / 22,6 m"]),
], [10, 32, 12, 20, 26]));
C.push(legenda("Tabela", "Geometrias das torres candidatas (EPE, Figs. 4-19, 4-20, 4-21 e 4-23)."));
const lv = CFGS.map((c) => {
  const g = vlcc.filter((r) => r.config === c);
  const m = (k) => mx(g.map((r) => Math.abs(r[k])));
  return L([c, g.length, f(m("r1_desvio_%"), 2), f(m("x1_desvio_%"), 2), f(m("b1_desvio_%"), 2), faixa(g.map((r) => r["r0_desvio_%"]), 1), faixa(g.map((r) => r["x0_desvio_%"]), 1), f(m("b0_desvio_%"), 2)]);
});
C.push(tabela(["Config.", "Cabos", "|Δr₁| máx", "|Δx₁| máx", "|Δb₁| máx", "Δr₀", "Δx₀", "|Δb₀| máx"], lv, [12, 9, 12, 12, 12, 15, 15, 13]));
C.push(legenda("Tabela", "Desvio (%) dos parâmetros por km calculados pelo ATP (LINE CONSTANTS, 60 Hz, ρ = 1000 Ω·m) em relação às tabelas do Desafio2."));
const zs = (m, c) => z0.find((r) => r.para_raios === m && r.config === c);
C.push(P([`A sequência positiva e b₀ ficam praticamente iguais aos da EPE. Na sequência zero há um desvio sistemático: r₀ fica ${faixa(vlcc.map((r) => r["r0_desvio_%"]), 0)} % acima e x₀ ${faixa(vlcc.map((r) => -r["x0_desvio_%"]), 0)} % abaixo do Desafio2. É a mesma diferença do Trabalho 1. Ela vem dos para-raios, que a EPE não especifica. Trocar os para-raios desloca z₀ para os dois lados: na CSH6 Rail, com 2 OPGW, r₀ fica `,
  `${f(zs("2OPGW", "CSH6").r0_desvio_pct, 0)} % e x₀ ${f(zs("2OPGW", "CSH6").x0_desvio_pct, 0)} %; com 2 EHS, ${f(zs("2EHS", "CSH6").r0_desvio_pct, 0)} % e ${f(zs("2EHS", "CSH6").x0_desvio_pct, 0)} %. Por isso não calibramos z₀. A convenção do T1 foi mantida, igual para todos os cenários, e a Seção 5.3 mostra que ela não altera a ordem entre as configurações.`]));

C.push(H2("3.3 Modelo no ATP e regime permanente"));
C.push(P("O modelo copia o do exemplo do professor. Há dois casos independentes no mesmo arquivo. Cada um tem fonte AC3PH de 408 248,29 V de pico fase-terra (1 pu), 60 Hz, com Tstart = −1 s; equivalente LINERL3S (tipos 51–53); disjuntor SWIT_3XT; e a linha em quatro trechos LCC JMarti (23,33 + 46,67 + 46,67 + 23,33 km). A transposição é 1/6–1/3–1/3–1/6 (ABC, BCA, CAB, ABC), a mesma da LT 102–1503 no STB-65. Ajustes do JMarti: ρ = 1000 Ω·m, de 0,01 Hz em 8 décadas com 10 pontos por década, matriz T real a 10 kHz, efeito pelicular. No caso A a energização é por Poços, com Itajubá aberto; no caso B, por Itajubá, com Poços aberto. A linha atual usa os próprios cartões JMarti do STB-65. Δt = 2 µs; solver tpgigm. Os arquivos .atp são gerados e rodados por script."));
C.push(P("Antes dos transitórios, conferimos o regime de cada cenário (disjuntor fechado desde t = −1 s). A tensão no terminal aberto do ATP foi comparada com o quadripolo exato em Python, com o equivalente em série com a linha: V_aberto/E = 1/(A + Z_s·C)."));
const regAb = (c, caso) => reg.find((r) => r.cenario === c && r.caso === caso && r.no === "aberto");
const linReg = [["atual", ["atual"]], ...CFGS.map((c) => [c, cr.filter((r) => r.config === c).map((r) => r.cenario)])].map(([nome, cens]) => {
  const a = cens.map((c) => regAb(c, "A")), b = cens.map((c) => regAb(c, "B"));
  const dmax = mx([...a, ...b].map((r) => Math.abs(r.desvio_pct)));
  return L([nome === "atual" ? "Atual 3×Rail" : nome, faixa(a.map((r) => r.atp_pu), 3), faixa(a.map((r) => r.python_pu), 3), faixa(b.map((r) => r.atp_pu), 3), faixa(b.map((r) => r.python_pu), 3), f(dmax, 2)]);
});
C.push(tabela(["Linha", "Aberto (A), ATP", "Aberto (A), Python", "Aberto (B), ATP", "Aberto (B), Python", "|desvio| máx (%)"], linReg, [16, 17, 17, 17, 17, 16]));
C.push(legenda("Tabela", "Efeito Ferranti com os equivalentes (pu). A: energiza por Poços; B: energiza por Itajubá. Faixa sobre os cabos de cada configuração."));
C.push(P(`O desvio máximo nos 20 cenários é de ${f(mx(reg.map((r) => Math.abs(r.desvio_pct))), 2)} %, bem abaixo do limite de 2 % que adotamos para trocar o JMarti por Bergeron. Diferente do corredor de 6 fases do T1, o JMarti funcionou também nas torres planas de 6 subcondutores. A tensão no terminal aberto cresce com a capacitância da linha: as alternativas de SIL maior partem de um regime mais alto, e isso antecipa o resultado de (e) e (f).`));

C.push(H2("3.4 Implementação no ATPDraw"));
C.push(P("O circuito vencedor também foi montado na interface do ATPDraw 7.8 (projeto atpdraw/T2_CSH6_Bluejay.acp, no anexo). Partimos do projeto do exemplo do professor, que tem exatamente esta topologia. Trocamos os equivalentes LINERL3S de Poços e Itajubá, os oito LCC (quatro trechos por caso) pela geometria da 500CSH6 com 6×Bluejay (aba Data com os 18 subcondutores e os 2 para-raios; comprimentos de 23,33 e 46,67 km) e os textos. O ATPDraw calculou os LCC (Internal calculation) e rodou o caso (F2)."));
C.push(figura("figuras/fig_atpdraw_circuito.png"));
C.push(legenda("Figura", "Circuito no ATPDraw: fonte de 1 pu, equivalente de 60 Hz (LINERL3S), disjuntor e a LT em grupo (4 trechos LCC JMarti com transposição). Os dois casos estão no mesmo arquivo e são independentes."));
C.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W / 2, W / 2], borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, insideHorizontal: { style: BorderStyle.NONE }, insideVertical: { style: BorderStyle.NONE } },
  rows: [new TableRow({ children: ["figuras/fig_atpdraw_lcc_model.png", "figuras/fig_atpdraw_lcc_data.png"].map((a) => new TableCell({ width: { size: W / 2, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } }, children: [figura(a, 8.0)] })) })] }));
C.push(legenda("Figura", "Diálogo do LCC no ATPDraw (trecho a): à esquerda, o modelo JMarti (ρ = 1000 Ω·m, 0,01 Hz, 8 décadas, 10 pontos por década, matriz T a 10 kHz); à direita, a geometria dos subcondutores Bluejay (raios, resistência, posição na torre e no meio do vão)."));
const vsMax = mx(vssj.map((r) => Math.abs(r.dif_pu)));
const vaMax = mx(vadr.map((r) => Math.abs(r.dif_pu))), voMax = mx(vadr.map((r) => Math.abs(r.dif_mesma_orient_pu)));
C.push(P([`As varreduras do trabalho (milhares de simulações) foram geradas por script, com o mesmo formato de cartões que o ATPDraw escreve. Duas conferências mostram que os dois caminhos dão o mesmo modelo. `,
  B("(i)"), ` Montado pelo script, o exemplo São Simão–Jaguara do professor reproduz os picos que ele obteve no ATPDraw com diferença máxima de ${f(vsMax, 3)} pu nos 12 valores da Tabela 5 dele. `,
  B("(ii)"), ` O caso vencedor rodado no ATPDraw e no script, com fechamento em 16,67 ms, difere no máximo ${f(vaMax, 3)} pu por fase. Essa diferença vem da orientação da transposição: no arquivo do professor, o caso A energiza a linha pela ponta oposta. Com a mesma orientação, a diferença cai para ${f(voMax, 3)} pu, que é o resíduo de cada programa fazer o seu próprio ajuste JMarti. A orientação só redistribui o pico entre as fases, e o critério (e) usa o pior lado.`]));

// 4. Premissas
C.push(H1("4. Premissas"));
C.push(tabela(["Item", "Premissa adotada"], [
  L(["Cenários (D1)", "19 alternativas de circuito simples com SIL ≥ 1,3 × SIL atual; normalização min-max sobre elas; a linha atual é referência e fica fora da normalização"]),
  L(["Carga de (b) e (c) (D2)", "P = 921 MW (SIL atual), fp = 0,92 indutivo, a mesma para todos (fp como nos DEFAULTS de lt138kv_polygon7.py); sensibilidade com fp = 1"]),
  L(["Item (f) (D3)", "curto franco fase A–terra no terminal aberto, presente antes do fechamento; pico nas fases sãs (B, C), no terminal aberto e na barra da fonte"]),
  L(["Equivalentes (D4)", "sem cargas e sem a linha (método do professor); sensibilidade com o CSV do GitHub"]),
  L(["P máxima e perfil (D5)", "P_max = V²/(x₁ℓ) e ΔV% = I(R cosφ + X senφ)/(V/√3) (cinco_criterios.md)"]),
  L(["Manobra (D6)", "3 polos simultâneos; 34 instantes de fechamento em um ciclo (16,67 a 33,17 ms, passo 0,5 ms); vale o pior instante e o pior lado; Tmax = 200 ms"]),
  L(["Linha (D7)", "LCC JMarti, 4 trechos com transposição; para-raios e flechas pela convenção do T1"]),
  L(["Proteções", "sem resistor de pré-inserção, sem para-raios de ZnO e sem reatores, como no exemplo do professor: os picos servem para comparar as alternativas, não para dimensionar o projeto"]),
], [22, 78]));
C.push(legenda("Tabela", "Premissas (o enunciado não fixa esses pontos). Detalhes e fontes em DECISOES.md."));

// 5. Transitorios
C.push(H1("5. Sobretensões de energização — critérios (e) e (f)"));
C.push(H2("5.1 Resultados por configuração"));
const linT = [["atual", ["atual"]], ...CFGS.map((c) => [c, cr.filter((r) => r.config === c).map((r) => r.cenario)])].map(([nome, cens]) => {
  const p = cens.map((c) => trOf(c)), s = cens.map((c) => trOf(c, "com_linha_CSV"));
  return L([nome === "atual" ? "Atual 3×Rail" : nome, faixa(p.map((r) => r.e_pu)), faixa(p.map((r) => r.f_pu)),
    [...new Set(p.map((r) => r.e_pior_lado))].join("/").replace("Pocos", "Poços").replace("Itajuba", "Itajubá"),
    faixa(s.map((r) => r.e_pu)), faixa(s.map((r) => r.f_pu))], nome === "CSH6");
});
C.push(tabela(["Linha", "(e) principal", "(f) principal", "Pior lado em (e)", "(e) CSV", "(f) CSV"], linT, [17, 16, 16, 17, 17, 17]));
C.push(legenda("Tabela", "Picos máximos (pu de 408,25 kV) no pior instante de fechamento e no pior lado. (e): terminal aberto. (f): fases sãs, terminal aberto ou barra da fonte; o pior lado em (f) foi sempre Itajubá, no terminal aberto."));
C.push(figura("figuras/fig_transitorios.png"));
C.push(legenda("Figura", "Critérios (e) e (f) por cenário. Cheio: equivalentes sem a linha (principal). Vazio: equivalentes do CSV."));
C.push(P([`As sobretensões crescem com a SIL: atual < CST4 ≈ CSH2 < CSH6 < CSH7. Uma linha de SIL maior tem Zc menor e mais capacitância. Contra as mesmas fontes fracas, ela parte de um regime mais alto (Tabela 6) e oscila mais. Com os equivalentes principais, o pior lado nas alternativas é sempre Itajubá, a barra mais fraca; na linha atual, em (e), Poços fica ligeiramente pior. Com os equivalentes do CSV, o pior lado em (e) passa a ser Poços na ${cfgPocosCSV.join(" e na ")}; em (f) continua Itajubá. `,
  `A diferença entre as configurações chega a ${f(trOf("CSH7_Rail").e_pu - trOf("CST4_Rail").e_pu, 2)} pu em (e). Dentro de uma mesma torre, os cabos quase não mudam o resultado: na CSH6, (e) varia ${f(mx(cr.filter((r) => r.config === "CSH6").map((r) => trOf(r.cenario).e_pu)) - mn(cr.filter((r) => r.config === "CSH6").map((r) => trOf(r.cenario).e_pu)), 3)} pu entre os 8 cabos. Nas alternativas, os equivalentes do CSV, mais fortes, reduzem (e) em ${faixa(candCr.map((r) => trOf(r.cenario).e_pu - trOf(r.cenario, "com_linha_CSV").e_pu), 2)} pu e (f) em ${faixa(candCr.map((r) => trOf(r.cenario).f_pu - trOf(r.cenario, "com_linha_CSV").f_pu), 2)} pu, mas a ordem entre as configurações se mantém. Na linha atual, (f) cai ${f(trOf("atual").f_pu - trOf("atual", "com_linha_CSV").f_pu, 2)} pu e (e) sobe ${f(trOf("atual", "com_linha_CSV").e_pu - trOf("atual").e_pu, 2)} pu.`]));
C.push(H2("5.2 Formas de onda do cenário vencedor"));
C.push(figura("figuras/fig_varredura_vencedor.png"));
C.push(legenda("Figura", "500CSH6 6×Bluejay: pico no terminal aberto em função do instante de fechamento, energizando por Poços e por Itajubá."));
C.push(figura("figuras/fig_onda_vencedor.png"));
C.push(legenda("Figura", "500CSH6 6×Bluejay, pior fechamento de (e) e de (f), energização por Itajubá: tensões na barra da fonte e no terminal aberto. Tracejado: instante de fechamento."));
const oe = osc.filter((r) => r.item === "e"), of_ = osc.filter((r) => r.item === "f");
const ofA = of_.filter((r) => r.no === "aberto"), ofF = of_.filter((r) => r.no === "fonte");
const Lita = eqRow("sem_linha_PRINCIPAL", 1503);
C.push(P([`Depois do fechamento, a indutância do equivalente de Itajubá (L₁ = ${f(Lita.L1_mH, 0)} mH) oscila com a capacitância da linha. A frequência medida pela FFT do caso simulado (tensão menos o regime pós-manobra) é de `,
  B(`${faixa(osc.map((r) => r.f_dominante_FFT_Hz), 0)} Hz`), `. É baixa em comparação com a onda viajante (cerca de 500 Hz em 140 km), mas fica acima de 60 Hz. O amortecimento é fraco: o ajuste de um modo exponencial dá constante de tempo de ${faixa(osc.map((r) => r.tau_ajuste_ms), 0)} ms, conforme a fase, da ordem de 2L₁/R₁. Somada à onda viajante, essa oscilação mantém picos de 1,5 a 2 pu durante toda a janela simulada, mais de 100 ms depois do fechamento (figura acima).`]));
C.push(P([`Em (f), as fases sãs também sobem em regime. É o fator de falta à terra, alto porque a reatância de sequência zero do equivalente de Itajubá é ${f(Lita.X0_sobre_X1, 1)} vezes a de sequência positiva, somado ao efeito Ferranti da linha em vazio. Medida no caso ATP com o disjuntor e a falta fechados desde t = −1 s, a tensão de 60 Hz das fases sãs em regime é de `,
  B(`${faixa(ofA.map((r) => r.regime_60Hz_pu), 2)} pu no terminal aberto`), ` e de ${faixa(ofF.map((r) => r.regime_60Hz_pu), 2)} pu na barra da fonte. O mesmo valor aparece no fim da simulação transitória (${faixa(ofA.map((r) => r.fim_transitorio_60Hz_pu), 2)} pu). Sem a falta, o regime é só o Ferranti (${faixa(oe.filter((r) => r.no === "aberto").map((r) => r.regime_60Hz_pu), 2)} pu). A oscilação de ${f(mn(osc.map((r) => r.f_dominante_FFT_Hz)), 0)} Hz se sobrepõe a essa sobretensão temporária sustentada, e por isso (f) é o critério mais severo. Na prática, ela exigiria resistor de pré-inserção, reatores ou para-raios, fora do escopo deste estudo.`]));
C.push(H2("5.3 Sensibilidade aos para-raios (sequência zero)"));
const linZ = CFGS.map((c) => L([`${c} Rail`, ...["T1", "2OPGW", "2EHS"].map((m) => f(zs(m, c).f_pu, 3)), ...["T1", "2OPGW", "2EHS"].map((m) => f(zs(m, c).e_pu, 3))]));
C.push(tabela(["Linha", "(f) OPGW+EHS", "(f) 2 OPGW", "(f) 2 EHS", "(e) OPGW+EHS", "(e) 2 OPGW", "(e) 2 EHS"], linZ, [16, 14, 14, 14, 14, 14, 14]));
C.push(legenda("Tabela", "Critérios (e) e (f) (pu) com três conjuntos de para-raios, equivalentes principais. A ordem CST4 < CSH2 < CSH6 < CSH7 em (f) se mantém nos três."));
C.push(P([`Também testamos o modelo de linha. O JMarti não reproduz as perdas de 60 Hz da linha (Seção 6); para verificar se isso altera o amortecimento da oscilação de 138 Hz, repetimos a varredura completa em Bergeron (parâmetros constantes a 60 Hz) para ${sberg.map((r) => nomeCen(r.cenario)).join(", ")}. A diferença ficou em ${faixa(sberg.map((r) => r.dif_e_pu), 3)} pu em (e) e ${faixa(sberg.map((r) => r.dif_f_pu), 3)} pu em (f), e a ordem entre as configurações se manteve.`]));

// 6. Regime
C.push(H1("6. Critérios de regime (a) a (d) e tabela geral"));
const dReg = candCr.map((r) => r.b_regulacao_quadripolo_pct - r.b_dV_pct);
const dPerd = candCr.map((r) => 100 * (r.c_perdas_quadripolo_MW / r.c_perdas_MW - 1));
function inversoes(a, b) {
  const out = [];
  for (let i = 0; i < candCr.length; i++) for (let j = i + 1; j < candCr.length; j++) {
    const x = candCr[i], y = candCr[j];
    if ((x[a] - y[a]) * (x[b] - y[b]) < 0) out.push(Math.abs(x[a] - y[a]));
  }
  return out;
}
const invB = inversoes("b_dV_pct", "b_regulacao_quadripolo_pct"), invC = inversoes("c_perdas_MW", "c_perdas_quadripolo_MW");
C.push(P(["Com a carga de 921 MW e fp = 0,92 (I = ", f(crOf("atual").I_carga_A, 0), " A), as fórmulas de cinco_criterios.md dão os valores da tabela a seguir. Ampacidade: valor normal do Desafio2. Perfil de tensão: ΔV% pela fórmula do professor. Perdas: 3I²r₁ℓ. P máxima: V²/(x₁ℓ). O CSV também traz as versões pelo quadripolo exato. Nos candidatos, a regulação por esse método fica ",
  `${faixa(dReg, 1)} ponto acima do ΔV% e as perdas ficam ${faixa(dPerd.map((x) => -x), 0)} % abaixo`, `. A ordem entre os cenários praticamente não muda: inverte-se só ${parS(invB.length)} em ΔV (diferença de ${f(mx([0, ...invB]), 2)} ponto) e ${parS(invC.length)} nas perdas (${f(mx([0, ...invC]), 2)} MW).`]));
const ordemCen = ["atual", ...ar.filter((r) => r.candidato === "True" || r.candidato === true).map((r) => r.cenario)];
const linG = ordemCen.map((c) => {
  const r = crOf(c), t = trOf(c), a = arOf(c);
  return L([nomeCen(c), fi(r.SIL_MW), fi(r.a_ampacidade_A), f(r.b_dV_pct, 2), f(r.c_perdas_MW, 2), fi(r.d_Pmax_MW), f(t.e_pu, 3), f(t.f_pu, 3),
    c === "atual" ? "ref." : f(a.area_pct_principal, 1)], c === VENC);
});
C.push(tabela(["Cenário", "SIL (MW)", "(a) I normal (A)", "(b) ΔV (%)", "(c) Perdas (MW)", "(d) P máx (MW)", "(e) (pu)", "(f) (pu)", "Área (%)"], linG, [17, 10, 11, 10, 11, 11, 10, 10, 10], { size: 16 }));
C.push(legenda("Tabela", "Critérios de todos os cenários, ordenados pela área do radar principal. A linha atual é só referência; sua ampacidade foi estimada como 3 vezes a capacidade por subcondutor do 4×Rail do Desafio2 (3 190/4 = 797,5 A). P máx é o limite teórico da linha isolada, V²/(x₁ℓ)."));

const cg = carga.filter((r) => r.cenario !== "atual");
C.push(P([`Os critérios (b) e (c) também foram simulados no ATP, com a linha carregada: fonte ideal de 1 pu em Poços, a LT e uma carga de impedância constante em Itajubá que absorve 921 MW com fp 0,92 a 1 pu (carga_atp.py). Em Bergeron, o ATP reproduz o quadripolo exato: a tensão na carga fica a até ${f(mx(carga.map((r) => Math.abs(r.desvio_Vr_bergeron_pct))), 3)} % e as perdas a até ${f(mx(carga.map((r) => Math.abs(r.desvio_perdas_bergeron_pct))), 1)} %. Para a CSH6 6×Bluejay, ΔV = ${f(carga.find((r) => r.cenario === VENC).dV_bergeron_pct, 2)} % e perdas de ${f(carga.find((r) => r.cenario === VENC).perdas_bergeron_MW, 2)} MW. `,
  `Com JMarti a tensão também confere (até ${f(mx(carga.map((r) => Math.abs(r.desvio_Vr_jmarti_pct))), 2)} %), mas as perdas não: o ajuste em frequência não resolve perdas da ordem de 0,5 % da potência, e chega a dar valores negativos (${faixa(cg.map((r) => r.perdas_jmarti_MW), 1)} MW). Por isso o JMarti fica para os transitórios e os critérios de regime saem do quadripolo, conferidos em Bergeron.`]));C.push(P("Os critérios de regime favorecem as linhas de SIL maior e os cabos maiores. A CSH7 tem a menor reatância, e portanto o menor ΔV e a maior P máxima. Bluejay, com a menor resistência, dá as menores perdas em cada torre. A ampacidade satura em 4 000 A, o teto da tabela da EPE para 6 subcondutores, na maioria dos cabos dessas torres. Já (e) e (f) apontam o contrário. Esse conflito é o centro da análise, como o custo no exemplo de 138 kV do professor."));

// 7. Radar
C.push(H1("7. Análise multicritério (radar)"));
C.push(P(["Cada critério foi normalizado pelo mínimo e máximo dos 19 candidatos. Nos critérios em que menor é melhor ((b), (c), (e), (f)), a nota foi invertida, como em lt138kv_polygon7.py. Com N = 6 vértices, a área do polígono é A = ½ sen(2π/N) Σ sᵢ sᵢ₊₁. O máximo, com todas as notas iguais a 1, é (N/2) sen(2π/N), e a área é dada em % desse máximo. A linha atual aparece tracejada, na mesma escala, cortada entre 0 e 1."]));
C.push(figura("radar_principal.png"));
C.push(legenda("Figura", "Radar principal (equivalentes sem a linha, carga de 921 MW com fp 0,92) e área por cenário."));
const top = ar.filter((r) => r.candidato === "True" || r.candidato === true).slice(0, 5);
const rk = (v) => `${f(v, 1)}`;
C.push(tabela(["Cenário", "Principal", "Equiv. CSV", "fp = 1", "Média das ordens", "Média das ordens (CSV)"],
  top.map((r) => L([nomeCen(r.cenario), `${rk(r.area_pct_principal)} (${r.rank_principal})`, `${rk(r.area_pct_csv)} (${r.rank_csv})`, `${rk(r.area_pct_fp1)} (${r.rank_fp1})`,
    `${rk(r.area_pct_media_ordens)} (${r.rank_media_ordens})`, `${rk(r.area_pct_media_ordens_csv)} (${r.rank_media_ordens_csv})`], r.cenario === VENC)),
  [20, 15, 15, 15, 17, 18]));
C.push(legenda("Tabela", "Área (% do máximo) e posição dos cinco primeiros nas variantes de análise."));
const v = arOf(VENC), w = arOf(RIVAL);
C.push(P([`Na ordem de eixos do enunciado, a CSH6 6×Bluejay (${f(v.area_pct_principal, 1)} %) e a CSH7 6×Bluejay (${f(w.area_pct_principal, 1)} %) ficam empatadas. A diferença de ${f(v.area_pct_principal - w.area_pct_principal, 1)} ponto é menor que o efeito de premissas que não controlamos: com os equivalentes do CSV, a ordem dos dois se inverte. O empate vem da geometria do polígono. A CSH7 tem nota máxima nos quatro critérios de regime, que são vizinhos no radar, e nota zero em (e) e (f), então sua área depende de quais eixos ficam lado a lado.`]));
C.push(P(["Para desempatar, usamos uma métrica que não depende da ordem dos eixos: a área média sobre as 60 ordenações distintas dos seis vértices. Em média, cada par de critérios é vizinho com a mesma probabilidade, e a média tem forma fechada: ",
  I("Ā = Σᵢ<ⱼ sᵢ sⱼ / 15 = [(Σs)² − Σs²] / 30"), ` (em fração do máximo). Ela premia o equilíbrio entre os critérios e penaliza notas zero. Por essa métrica a CSH6 6×Bluejay vence com folga: ${f(v.area_pct_media_ordens, 1)} % contra ${f(w.area_pct_media_ordens, 1)} %, e ${f(v.area_pct_media_ordens_csv, 1)} % contra ${f(w.area_pct_media_ordens_csv, 1)} % com os equivalentes do CSV. Com fp = 1 ela também vence na ordem do enunciado (${f(v.area_pct_fp1, 1)} % contra ${f(w.area_pct_fp1, 1)} %). Ao todo, fica em primeiro em 4 das 5 variantes.`]));
C.push(figura("radar_csh6.png"));
C.push(legenda("Figura", "Radar secundário: os 8 cabos da 500CSH6, com a normalização do conjunto amplo. Dentro de uma mesma torre, (e) e (f) quase não variam, e o maior cabo vence."));
C.push(figura("radar_sensibilidade_csv.png"));
C.push(legenda("Figura", "Sensibilidade: critérios (e) e (f) com os equivalentes do CSV do GitHub."));

// 8. Conclusoes
C.push(H1("8. Conclusões e limitações"));
const vr = crOf(VENC), wr = crOf(RIVAL), at = crOf("atual");
C.push(item([B("Resultado: 500CSH6 com 6×Bluejay. "), `SIL de ${fi(vr.SIL_MW)} MW (${f(vr.SIL_MW / at.SIL_MW, 2)} vez a atual), ampacidade de ${fi(vr.a_ampacidade_A)} A (o teto da tabela da EPE para 6 subcondutores), ΔV de ${f(vr.b_dV_pct, 2)} % (${f(at.b_dV_pct, 2)} % na atual), perdas de ${f(vr.c_perdas_MW, 2)} MW (${f(at.c_perdas_MW, 2)} MW na atual) e P máxima teórica da linha isolada, V²/(x₁ℓ), de ${fi(vr.d_Pmax_MW)} MW.`]));
C.push(item([B("O que se paga pela escolha: "), `em relação à linha atual, as sobretensões sobem de ${f(trOf("atual").e_pu, 2)} para ${f(trOf(VENC).e_pu, 2)} pu em (e) e de ${f(trOf("atual").f_pu, 2)} para ${f(trOf(VENC).f_pu, 2)} pu em (f). Em troca, a ampacidade passa de cerca de ${fi(Math.round(at.a_ampacidade_A / 10) * 10)} A para ${fi(vr.a_ampacidade_A)} A (+${f(100 * (vr.a_ampacidade_A / at.a_ampacidade_A - 1), 0)} %), as perdas caem ${f(100 * (1 - vr.c_perdas_MW / at.c_perdas_MW), 0)} % (de ${f(at.c_perdas_MW, 1)} para ${f(vr.c_perdas_MW, 1)} MW) e o ΔV cai de ${f(at.b_dV_pct, 1)} % para ${f(vr.b_dV_pct, 1)} %.`]));
C.push(item(`É o compromisso entre regime e sobretensão. A CSH7 6×Bluejay tem a mesma ampacidade e as mesmas perdas e é melhor em ΔV e P máxima, mas tem as maiores sobretensões: ${f(trOf(RIVAL).e_pu, 2)} pu em (e) e ${f(trOf(RIVAL).f_pu, 2)} pu em (f), contra ${f(trOf(VENC).e_pu, 2)} e ${f(trOf(VENC).f_pu, 2)} pu da CSH6 6×Bluejay. Na ordem de eixos do enunciado as duas empatam; a métrica independente da ordem e a variante com fp = 1 desempatam a favor da CSH6.`));
C.push(item(`Aumentar a SIL eleva as sobretensões de energização. Com os equivalentes principais, energizar por Itajubá, a barra mais fraca, é sempre o caso mais severo nas alternativas; com os equivalentes do CSV, Poços passa a ser o pior lado em (e) na ${cfgPocosCSV.join(" e na ")}. Dentro de uma mesma torre, a escolha do cabo quase não muda (e) e (f), e os critérios de regime favorecem o maior cabo, como no exemplo de 138 kV.`));
C.push(item("A escolha dos equivalentes muda os picos em até 0,4 pu, mas não a ordem entre configurações. A sequência zero das linhas difere da EPE (para-raios não especificados), mas a ordem em (f) resiste à troca dos para-raios."));
C.push(item("Limitações: os picos são de manobra determinística, com 3 polos simultâneos, sem resistor de pré-inserção, para-raios ou reatores. Servem para comparar as alternativas, não para dimensionar o projeto. Custo e faixa de servidão não entram no radar. P máxima é o limite teórico V²/(x₁ℓ) da linha, sem a rede."));

// 9. Referencias
C.push(H1("9. Referências e arquivos"));
for (const t of [
  "Enunciado do Trabalho 2 (Classroom, 02/12/2026) e exemplo de radar (fig_radar_bars.pdf).",
  "GitHub da disciplina acslima/EEE457: data/Desafio2 (tabelas e sil_ckt.py), sistema_teste/STB65_equivalentes (matriz nodal e zcc_60hz.py), scripts/lt138kv_polygon7.py, intro_notebooks/cinco_criterios.md, aplicativo-lt/condutores-caa.csv.",
  "Exemplo do professor: Energização da LT 500 kV São Simão–Jaguara (STB-65), dez. 2026.",
  "EPE-DEE-NT-012/2018-rev1 — Definição de parâmetros iniciais para o planejamento de linhas de transmissão aéreas.",
  "Sistema-teste STB-65 (stb-65.pdf) e aulas de compensação de LT de 500 kV (27/10/2026).",
  "Projeto ATPDraw do caso vencedor: atpdraw/T2_CSH6_Bluejay.acp (com o .atp, os .pch e o .lis gerados pelo ATPDraw).",
  "Arquivos deste trabalho (pasta 13_Trabalho2_resolucao): DECISOES.md, RESULTADOS.md, equivalentes.csv, validacao_lcc.csv, regime.csv, transitorios.csv, sens_z0.csv, criterios_regime.csv, areas.csv, cenarios/<cenário>/ (.atp, .lis e figuras do pior caso) e scripts/.",
]) C.push(item(t));

// ---------- documento ----------
const doc = new Document({
  creator: "Grupo EEE457", title: "Trabalho 2 — LT 500 kV Poços de Caldas–Itajubá",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 300, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "2F5496" }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, right: 1134, bottom: 1134, left: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], size: 18 })] })] }) },
    children: C,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(SAIDA, b); console.log("ok", SAIDA, nTab, "tabelas", nFig, "figuras"); });
