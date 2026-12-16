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
const rberg = lerCSV("robustez_bergeron.csv");
const rehs = lerCSV("robustez_ehs.csv");
const rfino = lerCSV("robustez_fino.csv");
const rfalta = lerCSV("robustez_falta.csv");
const rradar = lerCSV("robustez_radar.csv");
const audk = lerCSV("auditoria_constantes.csv");
const audf = lerCSV("auditoria_regime_f.csv");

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
C.push(P(`Itajubá é a barra mais fraca (${fi(eqRow("sem_linha_PRINCIPAL", 1503).Scc3f_MVA)} MVA contra ${fi(eqRow("sem_linha_PRINCIPAL", 102).Scc3f_MVA)} MVA em Poços), então tende a ser o lado mais severo nas energizações. Com a linha na rede (CSV), as duas barras parecem mais fortes porque cada uma enxerga a outra pela própria linha. Para estudar a energização da própria linha, esse equivalente conta a linha duas vezes.`));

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
const maxk = (k) => mx(audk.map((r) => Math.abs(r[`${k}_dif_atp_pct`])));
C.push(P([`A sequência positiva e b₀ ficam praticamente iguais aos da EPE. Na sequência zero há um desvio sistemático: r₀ fica ${faixa(vlcc.map((r) => r["r0_desvio_%"]), 0)} % acima e x₀ ${faixa(vlcc.map((r) => -r["x0_desvio_%"]), 0)} % abaixo do Desafio2. Os cabos para-raios são os mesmos da EPE (Anexo 6.1: OPGW de 13,3 mm com 0,698 Ω/km e aço EAR 3/8" com 4,1889 Ω/km), assim como o solo de 1000 Ω·m. O que muda é o aterramento: consideramos os dois para-raios contínuos, como no exemplo do professor. Se o cabo de aço for seccionado e só o OPGW for contínuo, o desvio cai para no máximo ${f(mx(rehs.map((r) => Math.abs(r.r0_desvio_pct))), 1)} % em r₀ e ${f(mx(rehs.map((r) => Math.abs(r.x0_desvio_pct))), 1)} % em x₀, o que indica ser essa a hipótese da EPE. Mantivemos a convenção do professor, igual para todos os cenários; a Seção 5.3 mostra que a escolha muda pouco (e) e (f): a CSH7 segue a mais severa, depois a CSH6, e CST4 e CSH2 ficam próximas.`]));
C.push(P(`O LINE CONSTANTS do ATP também foi conferido com um cálculo próprio (Carson com profundidade complexa, impedância interna por funções de Bessel, subcondutores explícitos). Nos 19 cenários a diferença máxima é de ${f(mx([maxk("r1"), maxk("x1"), maxk("b1")]), 2)} % na sequência positiva e de ${f(mx([maxk("r0"), maxk("x0")]), 1)} % na zero.`));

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
C.push(P("O circuito vencedor foi montado e rodado na interface do ATPDraw 7.8, em dois projetos (pasta atpdraw do anexo): T2_CSH6_Bluejay_item_e.acp, energização sem defeito, e T2_CSH6_Bluejay_item_f.acp, energização com uma fase em curto. Cada projeto tem os dois casos pedidos, energização por Poços (A) e por Itajubá (B). Partimos do projeto do exemplo do professor: trocamos os equivalentes (LINERL3S), os oito LCC pela geometria da 500CSH6 com 6×Bluejay (18 subcondutores e 2 para-raios; trechos de 23,33 e 46,67 km) e os instantes de fechamento, que são os piores de cada lado na varredura. No item (f) acrescentamos uma chave trifásica para a terra no terminal aberto, com o polo da fase A fechado desde t = −1 s e os outros dois sempre abertos."));
C.push(figura("figuras/fig_atpdraw_item_e.png"));
C.push(legenda("Figura", "Item (e) no ATPDraw: fonte de 1 pu atrás do equivalente de 60 Hz (LINERL3S), disjuntor e a LT em grupo (4 trechos LCC JMarti com transposição). Os dois casos são independentes."));
C.push(figura("figuras/fig_atpdraw_item_f.png"));
C.push(legenda("Figura", "Item (f) no ATPDraw: o mesmo circuito com a fase A em curto franco para a terra no terminal aberto."));
C.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W / 2, W / 2], borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, insideHorizontal: { style: BorderStyle.NONE }, insideVertical: { style: BorderStyle.NONE } },
  rows: [new TableRow({ children: ["figuras/fig_atpdraw_lcc_model.png", "figuras/fig_atpdraw_lcc_data.png"].map((a) => new TableCell({ width: { size: W / 2, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } }, children: [figura(a, 8.0)] })) })] }));
C.push(legenda("Figura", "Diálogo do LCC no ATPDraw (trecho a): à esquerda, o modelo JMarti (ρ = 1000 Ω·m, 0,01 Hz, 8 décadas, 10 pontos por década, matriz T a 10 kHz); à direita, a geometria dos subcondutores Bluejay (raios, resistência, posição na torre e no meio do vão)."));
const vsMax = mx(vssj.map((r) => Math.abs(r.dif_pu)));
const ad = (it, lado) => vadr.filter((r) => r.item === it && r.energiza_por === lado && r.no === "aberto").sort((a, b) => b.script_pu - a.script_pu)[0];
const adL = [["e", "Pocos"], ["e", "Itajuba"], ["f", "Pocos"], ["f", "Itajuba"]].map(([it, l]) => { const r = ad(it, l);
  return L([`(${it})`, l === "Pocos" ? "Poços" : "Itajubá", f(r.tclose_ms, 2), r.fase, f(r.atpdraw_pu, 3), f(r.script_pu, 3), f(r.dif_pu, 3)]); });
C.push(tabela(["Item", "Energiza por", "Fechamento (ms)", "Fase", "ATPDraw (pu)", "Script (pu)", "Diferença (pu)"], adL, [10, 16, 16, 10, 16, 16, 16]));
C.push(legenda("Tabela", "Pico no terminal aberto da 500CSH6 6×Bluejay: projetos rodados no ATPDraw e o mesmo caso na varredura por script."));
C.push(P([`As varreduras (milhares de simulações) foram geradas por script, com o mesmo formato de cartões que o ATPDraw escreve, e rodadas no mesmo solver. No pico que define cada critério, os dois caminhos diferem no máximo ${f(mx([["e", "Pocos"], ["e", "Itajuba"], ["f", "Pocos"], ["f", "Itajuba"]].map(([i, l]) => Math.abs(ad(i, l).dif_pu))), 3)} pu; nas demais fases e na barra da fonte, até ${f(mx(vadr.map((r) => Math.abs(r.dif_pu))), 3)} pu. A diferença vem do ajuste JMarti: o ATPDraw usa rotina própria (opção Internal calculation) e o script usa a do ATP. O montador por script também reproduz o exemplo São Simão–Jaguara do professor, com diferença máxima de ${f(vsMax, 3)} pu nos 12 picos da Tabela 5 dele.`]));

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
  `A diferença entre as configurações chega a ${f(trOf("CSH7_Rail").e_pu - trOf("CST4_Rail").e_pu, 2)} pu em (e). Dentro de uma mesma torre, os cabos quase não mudam o resultado: na CSH6, (e) varia ${f(mx(cr.filter((r) => r.config === "CSH6").map((r) => trOf(r.cenario).e_pu)) - mn(cr.filter((r) => r.config === "CSH6").map((r) => trOf(r.cenario).e_pu)), 3)} pu entre os 8 cabos. Nas alternativas, os equivalentes do CSV, mais fortes, reduzem (e) em ${faixa(candCr.map((r) => trOf(r.cenario).e_pu - trOf(r.cenario, "com_linha_CSV").e_pu), 2)} pu e (f) em ${faixa(candCr.map((r) => trOf(r.cenario).f_pu - trOf(r.cenario, "com_linha_CSV").f_pu), 2)} pu. A CSH7 continua a mais severa, seguida da CSH6; CST4 e CSH2 praticamente empatam em (e). Na linha atual, (f) cai ${f(trOf("atual").f_pu - trOf("atual", "com_linha_CSV").f_pu, 2)} pu e (e) sobe ${f(trOf("atual", "com_linha_CSV").e_pu - trOf("atual").e_pu, 2)} pu.`]));
C.push(H2("5.2 Formas de onda do cenário vencedor"));
C.push(figura("figuras/fig_varredura_vencedor.png"));
C.push(legenda("Figura", "500CSH6 6×Bluejay: pico no terminal aberto em função do instante de fechamento, energizando por Poços e por Itajubá."));
C.push(figura("figuras/fig_onda_vencedor.png"));
C.push(legenda("Figura", "500CSH6 6×Bluejay, pior fechamento de (e) e de (f), energização por Itajubá: tensões na barra da fonte e no terminal aberto. Tracejado: instante de fechamento."));
const oe = osc.filter((r) => r.item === "e"), of_ = osc.filter((r) => r.item === "f");
const ofA = of_.filter((r) => r.no === "aberto"), ofF = of_.filter((r) => r.no === "fonte");
const Lita = eqRow("sem_linha_PRINCIPAL", 1503);
C.push(P([`Depois do fechamento, a indutância do equivalente de Itajubá (L₁ = ${f(Lita.L1_mH, 0)} mH) oscila com a capacitância da linha. A frequência medida pela FFT do caso simulado (tensão menos o regime pós-manobra) é de `,
  B(`${faixa(osc.map((r) => r.f_dominante_FFT_Hz), 0)} Hz`), `. É baixa em comparação com a onda viajante (cerca de 500 Hz em 140 km), mas fica acima de 60 Hz. O amortecimento é fraco: o ajuste de um modo exponencial dá constante de tempo de ${faixa(osc.map((r) => r.tau_ajuste_ms), 0)} ms, conforme a fase, da ordem de 2L₁/R₁. Somada à onda viajante, essa oscilação decai devagar: dez ciclos depois do fechamento ainda há picos de cerca de 1,5 pu em (e) e 1,7 pu em (f).`]));
C.push(P([`Em (f), as fases sãs também sobem em regime. É o fator de falta à terra, alto porque a reatância de sequência zero do equivalente de Itajubá é ${f(Lita.X0_sobre_X1, 1)} vezes a de sequência positiva, somado ao efeito Ferranti da linha em vazio. Medida no caso ATP com o disjuntor e a falta fechados desde t = −1 s, a tensão de 60 Hz das fases sãs em regime é de `,
  B(`${faixa(ofA.map((r) => r.regime_60Hz_pu), 2)} pu no terminal aberto`), ` e de ${faixa(ofF.map((r) => r.regime_60Hz_pu), 2)} pu na barra da fonte. O mesmo valor aparece no fim da simulação transitória (${faixa(ofA.map((r) => r.fim_transitorio_60Hz_pu), 2)} pu). Sem a falta, o regime é só o Ferranti (${faixa(oe.filter((r) => r.no === "aberto").map((r) => r.regime_60Hz_pu), 2)} pu). O regime com falta foi conferido sem o ATP, por componentes simétricas com o quadripolo exato: a diferença é de até ${f(mx(audf.map((r) => Math.abs(r.dif_pu))), 3)} pu. A oscilação de ${f(mn(osc.map((r) => r.f_dominante_FFT_Hz)), 0)} Hz se sobrepõe a essa sobretensão temporária sustentada, e por isso (f) é o critério mais severo. Na prática, ela exigiria resistor de pré-inserção, reatores ou para-raios, fora do escopo deste estudo.`]));
C.push(H2("5.3 Sensibilidades de (e) e (f)"));
const linZ = CFGS.map((c) => L([`${c} Rail`, ...["T1", "2OPGW", "2EHS"].map((m) => f(zs(m, c).f_pu, 3)), ...["T1", "2OPGW", "2EHS"].map((m) => f(zs(m, c).e_pu, 3))]));
C.push(tabela(["Linha", "(f) OPGW+EHS", "(f) 2 OPGW", "(f) 2 EHS", "(e) OPGW+EHS", "(e) 2 OPGW", "(e) 2 EHS"], linZ, [16, 14, 14, 14, 14, 14, 14]));
C.push(legenda("Tabela", "Critérios (e) e (f) (pu) com três conjuntos de para-raios, equivalentes principais. A ordem CST4 < CSH2 < CSH6 < CSH7 em (f) se mantém nos três."));
const rot = { aberto: "terminal aberto", meio: "meio da linha", fonte: "início da linha" };
const faltaL = ["CST4", "CSH2", "CSH6", "CSH7"].map((c) => { const g = (l, p) => f(rfalta.find((r) => r.cenario === `${c}_Bluejay` && r.local_falta === l && r.fase_falta === p).f_pu, 3);
  return L([`${c} Bluejay`, g("aberto", "A"), g("aberto", "B"), g("aberto", "C"), g("meio", "A"), g("fonte", "A")]); });
C.push(tabela(["Linha", "Fase A, terminal aberto", "Fase B, terminal aberto", "Fase C, terminal aberto", "Fase A, meio da LT", "Fase A, início da LT"], faltaL, [18, 17, 17, 17, 16, 16]));
C.push(legenda("Tabela", "Critério (f) (pu) conforme a fase em curto e o ponto da falta. A primeira coluna é a premissa adotada."));
const rb = rberg.filter((r) => r.cenario !== "atual");
C.push(P([`O enunciado não fixa a fase nem o ponto do curto. Trocar a fase ou levar a falta para o meio ou o início da linha muda (f) em no máximo ${f(mx(["CST4", "CSH2", "CSH6", "CSH7"].map((c) => { const g = rfalta.filter((r) => r.cenario === `${c}_Bluejay`), b = g.find((r) => r.local_falta === "aberto" && r.fase_falta === "A").f_pu; return mx(g.map((r) => Math.abs(r.f_pu - b))); })), 2)} pu, sem alterar a ordem CST4 < CSH2 < CSH6 < CSH7.`]));
C.push(P([`Também repetimos a varredura dos 19 cenários em três condições: passo de fechamento de 0,1 ms em vez de 0,5 ms, cabo de aço seccionado (Seção 3.2) e linha em Bergeron, com parâmetros constantes de 60 Hz, porque o ajuste JMarti não reproduz as perdas nessa frequência (Seção 6). O passo fino muda (e) em ${faixa(rfino.map((r) => r.e_dif_pu), 3)} pu e (f) em ${faixa(rfino.map((r) => r.f_dif_pu), 3)} pu; o cabo seccionado, ${faixa(rehs.map((r) => r.e_dif_pu), 3)} e ${faixa(rehs.map((r) => r.f_dif_pu), 3)} pu; o Bergeron, ${faixa(rb.map((r) => r.e_dif_pu), 3)} e ${faixa(rb.map((r) => r.f_dif_pu), 3)} pu. Reduzir Δt para 1 µs não muda os picos. As diferenças são pequenas, mas a Seção 7 mostra que pesam no desempate do radar.`]));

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
  `Com JMarti a tensão também confere (até ${f(mx(carga.map((r) => Math.abs(r.desvio_Vr_jmarti_pct))), 2)} %), mas as perdas não: o ajuste em frequência não resolve perdas da ordem de 0,5 % da potência, e chega a dar valores negativos (${faixa(cg.map((r) => r.perdas_jmarti_MW), 1)} MW). Por isso o JMarti fica para os transitórios e os critérios de regime saem do quadripolo, conferidos em Bergeron.`]));C.push(P("Os critérios de regime favorecem as linhas de SIL maior e os cabos maiores. A CSH7 tem a menor reatância, e portanto o menor ΔV e a maior P máxima. Bluejay, com a menor resistência, dá as menores perdas em cada torre. A ampacidade satura em 4 000 A, limite que a EPE adota em regime normal, na maioria dos cabos de 6 subcondutores. Já (e) e (f) apontam o contrário. Esse conflito é o centro da análise, como o custo no exemplo de 138 kV do professor."));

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
const nV = rradar.length, nEn = rradar.filter((r) => r.vence_enunciado === VENC).length, nMe = rradar.filter((r) => r.vence_media === VENC).length;
C.push(P([`Na ordem de eixos do enunciado, a CSH6 6×Bluejay tem a maior área (${f(v.area_pct_principal, 1)} %), mas a CSH7 6×Bluejay fica a ${f(v.area_pct_principal - w.area_pct_principal, 1)} ponto (${f(w.area_pct_principal, 1)} %). É um empate técnico. A CSH7 tem nota máxima nos quatro critérios de regime, que são vizinhos no radar, e nota zero ou quase zero em (e) e (f), o que lhe garante 50 % de área. A da CSH6 depende das notas intermediárias de (e) e (f) e oscila em torno desse valor. A tabela a seguir repete a análise mudando uma hipótese de cada vez.`]));
C.push(tabela(["Variante", "CSH6 Bluejay", "CSH7 Bluejay", "CSH6, média das ordens", "CSH7, média das ordens", "Ordens vencidas (CSH6 / CSH7 / outras)"],
  rradar.map((r) => L([String(r.variante).replace("0.5", "0,5").replace("0.92", "0,92").replace("0.1 em 0.1", "0,1 em 0,1").replace("JMarti. ", "JMarti; ").replace("ms. fp", "ms; fp"), f(r.area_CSH6_Bluejay, 1), f(r.area_CSH7_Bluejay, 1), f(r.media_CSH6_Bluejay, 1), f(r.media_CSH7_Bluejay, 1), `${r.ordens_CSH6_Bluejay} / ${r.ordens_CSH7_Bluejay} / ${r.ordens_outros}`])), [30, 12, 12, 14, 14, 18]));
C.push(legenda("Tabela", "Robustez do resultado: área (% do máximo) na ordem de eixos do enunciado, área média nas 60 ordens distintas dos eixos e quantas dessas 60 ordens cada finalista vence."));
C.push(P(["Para desempatar, usamos uma métrica que não depende da ordem dos eixos: a área média sobre as 60 ordenações distintas dos seis vértices. Em média, cada par de critérios é vizinho com a mesma probabilidade, e a média tem forma fechada: ",
  I("Ā = Σᵢ<ⱼ sᵢ sⱼ / 15 = [(Σs)² − Σs²] / 30"), ` (em fração do máximo). Ela premia o equilíbrio entre os critérios e penaliza notas zero. Na ordem do enunciado a CSH6 6×Bluejay vence em ${nEn} das ${nV} variantes da tabela, e a CSH7 6×Bluejay nas outras ${nV - nEn}. Pela área média, a CSH6 6×Bluejay fica à frente da CSH7 6×Bluejay em todas, com ${faixa(rradar.map((r) => r.media_CSH6_Bluejay), 1)} % contra ${faixa(rradar.map((r) => r.media_CSH7_Bluejay), 1)} %, e é a primeira em ${nMe} das ${nV}${nMe < nV ? `; na outra (${rradar.filter((r) => r.vence_media !== VENC).map((r) => String(r.variante).toLowerCase().replace(" ear ", " EAR ")).join(", ")}) ela empata com a ${[...new Set(rradar.filter((r) => r.vence_media !== VENC).map((r) => nomeCen(r.vence_media)))].join(", ")}, da mesma torre` : ""}. Por isso, e por ter a maior área no caso de referência, ela é o resultado adotado. Diferenças de até 0,05 pu entre cabos da mesma torre estão dentro da incerteza do ajuste JMarti e não devem ser interpretadas.`]));
C.push(figura("radar_csh6.png"));
C.push(legenda("Figura", "Radar secundário: os 8 cabos da 500CSH6, com a normalização do conjunto amplo. Dentro de uma mesma torre, (e) e (f) quase não variam, e o maior cabo vence."));
C.push(figura("radar_sensibilidade_csv.png"));
C.push(legenda("Figura", "Sensibilidade: critérios (e) e (f) com os equivalentes do CSV do GitHub."));

// 8. Conclusoes
C.push(H1("8. Conclusões e limitações"));
const vr = crOf(VENC), wr = crOf(RIVAL), at = crOf("atual");
C.push(item([B("Resultado: 500CSH6 com 6×Bluejay. "), `SIL de ${fi(vr.SIL_MW)} MW (${f(vr.SIL_MW / at.SIL_MW, 2)} vez a atual), ampacidade de ${fi(vr.a_ampacidade_A)} A (limite que a EPE adota em regime normal), ΔV de ${f(vr.b_dV_pct, 2)} % (${f(at.b_dV_pct, 2)} % na atual), perdas de ${f(vr.c_perdas_MW, 2)} MW (${f(at.c_perdas_MW, 2)} MW na atual) e P máxima teórica da linha isolada, V²/(x₁ℓ), de ${fi(vr.d_Pmax_MW)} MW.`]));
C.push(item([B("O que se paga pela escolha: "), `em relação à linha atual, as sobretensões sobem de ${f(trOf("atual").e_pu, 2)} para ${f(trOf(VENC).e_pu, 2)} pu em (e) e de ${f(trOf("atual").f_pu, 2)} para ${f(trOf(VENC).f_pu, 2)} pu em (f). Em troca, a ampacidade passa de cerca de ${fi(Math.round(at.a_ampacidade_A / 10) * 10)} A para ${fi(vr.a_ampacidade_A)} A (+${f(100 * (vr.a_ampacidade_A / at.a_ampacidade_A - 1), 0)} %), as perdas caem ${f(100 * (1 - vr.c_perdas_MW / at.c_perdas_MW), 0)} % (de ${f(at.c_perdas_MW, 1)} para ${f(vr.c_perdas_MW, 1)} MW) e o ΔV cai de ${f(at.b_dV_pct, 1)} % para ${f(vr.b_dV_pct, 1)} %.`]));
C.push(item(`É o compromisso entre regime e sobretensão. A CSH7 6×Bluejay tem a mesma ampacidade e as mesmas perdas e é melhor em ΔV e P máxima, mas tem as maiores sobretensões: ${f(trOf(RIVAL).e_pu, 2)} pu em (e) e ${f(trOf(RIVAL).f_pu, 2)} pu em (f), contra ${f(trOf(VENC).e_pu, 2)} e ${f(trOf(VENC).f_pu, 2)} pu da CSH6 6×Bluejay. Na ordem de eixos do enunciado as duas empatam na prática, e a vencedora muda com hipóteses de modelagem; a área média sobre as ordens dos eixos favorece a torre CSH6 em todas as variantes testadas.`));
C.push(item(`Aumentar a SIL eleva as sobretensões de energização. Com os equivalentes principais, energizar por Itajubá, a barra mais fraca, é sempre o caso mais severo nas alternativas; com os equivalentes do CSV, Poços passa a ser o pior lado em (e) na ${cfgPocosCSV.join(" e na ")}. Dentro de uma mesma torre, a escolha do cabo quase não muda (e) e (f), e os critérios de regime favorecem o maior cabo, como no exemplo de 138 kV.`));
C.push(item("A escolha dos equivalentes é a hipótese que mais pesa: muda os picos das alternativas em até 0,5 pu. O aterramento dos para-raios, o modelo da linha, a fase e o ponto do curto mudam menos de 0,1 pu."));
C.push(item("Limitações: os picos são de manobra determinística, com 3 polos simultâneos, sem resistor de pré-inserção, para-raios ou reatores. Servem para comparar as alternativas, não para dimensionar o projeto. Custo e faixa de servidão não entram no radar. P máxima é o limite teórico V²/(x₁ℓ) da linha, sem a rede."));

// 9. Referencias
C.push(H1("9. Referências e arquivos"));
for (const t of [
  "Enunciado do Trabalho 2 (Classroom, 02/12/2026) e exemplo de radar (fig_radar_bars.pdf).",
  "GitHub da disciplina acslima/EEE457: data/Desafio2 (tabelas e sil_ckt.py), sistema_teste/STB65_equivalentes (matriz nodal e zcc_60hz.py), scripts/lt138kv_polygon7.py, intro_notebooks/cinco_criterios.md, aplicativo-lt/condutores-caa.csv.",
  "Exemplo do professor: Energização da LT 500 kV São Simão–Jaguara (STB-65), dez. 2026.",
  "EPE-DEE-NT-012/2018-rev1 — Definição de parâmetros iniciais para o planejamento de linhas de transmissão aéreas.",
  "Sistema-teste STB-65 (stb-65.pdf) e aulas de compensação de LT de 500 kV (27/10/2026).",
  "Projetos ATPDraw do caso vencedor: atpdraw/T2_CSH6_Bluejay_item_e.acp e atpdraw/T2_CSH6_Bluejay_item_f.acp (com o .atp e o .lis de cada um).",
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
