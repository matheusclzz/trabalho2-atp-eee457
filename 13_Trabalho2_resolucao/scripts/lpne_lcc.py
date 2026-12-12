"""LCCs (JMarti) dos cenarios LPNE do T2: 500CSH6 (8 cabos), 500CSH2 (3), 500CST4 (3), 500CSH7 (5).

Geometrias: EPE-DEE-NT-012/2018-rev1, Figs. 4-19 (CSH2), 4-20 (CSH6), 4-21 (CSH7), 4-23 (CST4).
  - para-raios no topo (altura da estrutura = media da faixa da EPE); fases pelas cotas da figura;
  - meio do vao = torre - flecha normal (media da faixa); para-raios com 80 % da flecha (convencao do T1);
  - para-raios: OPGW 0,698 ohm/km d 1,33 cm (esq.) e EHS 4,1889 ohm/km d 0,914 cm (dir.), como no T1.
Cabos: diametro e alma de aco do condutores-caa.csv do professor (T/D = (D - d_aco)/(2D)).
Resistencia: calibrada para que o r1 do LINE CONSTANTS (60 Hz, efeito pelicular) reproduza o r1 do Desafio2
  (o mesmo r1 usado nos criterios de perdas), em duas passadas.
Validacao: r1 x1 b1 r0 x0 b0 do LINE CONSTANTS contra o Desafio2 -> ../validacao_lcc.csv (limite 3 %).
LT: 4 trechos 23,333 + 46,667 + 46,667 + 23,333 km, transposicao ABC / BCA / CAB / ABC (mesma do STB-65),
  nos B0102 -> T0071 -> T0072 -> T0073 -> B1503 -> C:/ATP/work/T2/lcc/<cenario>.lin (lido por montar_t2).

Uso: python lpne_lcc.py [CSH6 CSH2 CST4 CSH7]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd

import lcc_jmarti as lj
import seq_params
from lcc_jmarti import Condutor

GH = Path(r"C:/ATP/work/T2/gh/EEE457")
WORK = Path(r"C:/ATP/work/T2/lcc")
RAIZ = Path(__file__).resolve().parent.parent
seq_params.PASTA = WORK / "seq"

PR_ESQ = dict(td=".5", r=".698", ix=4, diam=1.33)
PR_DIR = dict(td=".5", r="4.1889", ix=4, diam=0.914)
TABELAS = {"CSH2": "Table_4-19_500CSH2.csv", "CSH6": "Table_4-20_500CSH6.csv",
           "CSH7": "Table_4-21_500CSH7.csv", "CST4": "Table_4-23_500CST4.csv"}
TRECHOS = [(70 / 3, "B0102", "T0071", "ABC"), (140 / 3, "T0071", "T0072", "BCA"),
           (140 / 3, "T0072", "T0073", "CAB"), (70 / 3, "T0073", "B1503", "ABC")]


def cabos_caa():
    d = pd.read_csv(GH / "aplicativo-lt" / "condutores-caa.csv", encoding="utf-8-sig")
    d = d.set_index(d["Nome comercial"].str.strip().str.upper())
    return d


def _pts_quadrado(s):
    h = s / 2
    return [(h, h), (-h, h), (-h, -h), (h, -h)]


def _pts_hexagono(s):
    a = s * math.sqrt(3) / 2
    return [(s, 0), (s / 2, a), (-s / 2, a), (-s, 0), (-s / 2, -a), (s / 2, -a)]


def _fmt(v):
    return f"{v:.5f}".rstrip("0") if v < 1 else f"{v:.4f}"


def geometria(cfg: str, cabo: str, r_sub: float) -> list[Condutor]:
    caa = cabos_caa().loc[cabo.upper()]
    D, da = caa["Diâmetro do cond. (mm)"], caa["Diâmetro da Alma de Aço (mm)"]
    fase = dict(td=f"{(D - da) / (2 * D):.4f}"[1:], r=_fmt(r_sub)[:8], ix=4, diam=round(D / 10, 4))
    if cfg == "CSH6":
        if caa["Num. de Fios de Al."] == 26:      # CAA 26/7
            topo, flecha = (41.0 + 41.1) / 2, (19.3 + 19.5) / 2
        else:                                      # CAA 45/7
            topo, flecha = (43.7 + 44.7) / 2, (22.2 + 23.2) / 2
        hf = topo - 9.0
        fases = [(1, -6.5, hf), (2, 0.0, hf), (3, 6.5, hf)]
        pts, xpr = _pts_hexagono(0.635), 15.0
    elif cfg == "CSH2":
        topo, flecha = (47.7 + 48.1) / 2, (23.1 + 23.4) / 2
        hf = topo - 9.98
        fases = [(1, -11.65, hf), (2, 0.0, hf), (3, 11.65, hf)]
        pts, xpr = _pts_quadrado(1.2), 10.78
    elif cfg == "CST4":
        topo, flecha = (48.8 + 49.1) / 2, (23.1 + 23.4) / 2
        fases = [(1, -7.5, topo - 12.04), (2, 0.0, topo - 4.54), (3, 7.5, topo - 12.04)]
        pts, xpr = _pts_quadrado(0.95), 6.2
    elif cfg == "CSH7":                            # mesma geometria do T1 (torres.csh7), so troca o cabo
        topo, flecha = 45.8, 22.6
        h = topo - 9.0
        lat = [(1.05, 0), (-1.05, 0), (0.525, 1.3), (-0.525, 1.3), (0.525, -1.3), (-0.525, -1.3)]
        cen = [(0.48, 0), (-0.48, 0), (0.24, 0.695), (-0.24, 0.695), (0.24, -0.695), (-0.24, -0.695)]
        c = []
        for f, x, p in ((1, -6.5, lat), (2, 0.0, cen), (3, 6.5, lat)):
            c += [Condutor(f, x=round(x + dx, 4), h_torre=round(h + dy, 4), h_meio=round(h - flecha + dy, 4), **fase)
                  for dx, dy in p]
        return c + _pr(topo, flecha, 15.0)
    else:
        raise ValueError(cfg)
    c = []
    for f, x, h in fases:
        c += [Condutor(f, x=round(x + dx, 4), h_torre=round(h + dy, 4), h_meio=round(h - flecha + dy, 4), **fase)
              for dx, dy in pts]
    return c + _pr(topo, flecha, xpr)


PR_MODO = "T1"   # "T1" = OPGW (esq.) + EHS (dir.); "2OPGW"; "2EHS" (sensibilidade de z0, VALIDACAO_T2 b)


def _pr(topo, flecha, x):
    hm = round(topo - 0.8 * flecha, 4)
    esq, dir_ = {"T1": (PR_ESQ, PR_DIR), "2OPGW": (PR_ESQ, PR_ESQ), "2EHS": (PR_DIR, PR_DIR)}[PR_MODO]
    return [Condutor(0, x=-x, h_torre=round(topo, 4), h_meio=hm, **esq),
            Condutor(0, x=x, h_torre=round(topo, 4), h_meio=hm, **dir_)]


def nome_cen(cfg, cabo):
    return f"{cfg}_{cabo}".replace(" ", "")


def linha_lin(cfg, cabo, conds) -> str:
    """4 blocos JMarti com os nos do STB-65 (B0102 ... B1503) e a transposicao embutida."""
    blocos = []
    for k, (km, de, para, ordem) in enumerate(TRECHOS):
        nome = f"{nome_cen(cfg, cabo)}_{k + 1}"
        pch = lj.rodar_jmarti(conds, km, WORK / "jm", nome).read_text("latin1")
        for pos, ph in enumerate(ordem, start=1):
            pch = pch.replace(f"IN_{pos:03d}", f"{de}{ph}").replace(f"OUT{pos:03d}", f"{para}{ph}")
        blocos.append(f"C {cfg} {cabo} trecho {k + 1} ({km:.3f} km, {ordem})\n" + pch.rstrip())
    return "\n".join(blocos) + "\n"


def main(cfgs):
    rows = []
    for cfg in cfgs:
        tab = pd.read_csv(GH / "data" / "Desafio2" / TABELAS[cfg], index_col=0)
        for _, t in tab.iterrows():
            n, cabo = int(t["Feixe/Cabo"].split("x")[0]), t["Feixe/Cabo"].split("x")[1].strip()
            alvo = dict(r1=t["r1 [Ω/km]"], x1=t["x1 [Ω/km]"], b1=t["b1 [μS/km]"],
                        r0=t["r0 [Ω/km]"], x0=t["x0 [Ω/km]"], b0=t["b0 [μS/km]"])
            r_sub = n * alvo["r1"]
            for _ in range(2):                                  # calibracao de R
                s = seq_params.seq(geometria(cfg, cabo, r_sub), nome_cen(cfg, cabo))
                r_sub *= alvo["r1"] / s["r1"]
            conds = geometria(cfg, cabo, r_sub)
            s = seq_params.seq(conds, nome_cen(cfg, cabo))
            row = dict(cenario=nome_cen(cfg, cabo), config=cfg, cabo=f"{n} x {cabo}", R_sub_ohm_km=r_sub)
            for k in alvo:
                row[f"{k}_atp"], row[f"{k}_desafio2"] = s[k], alvo[k]
                row[f"{k}_desvio_%"] = 100 * (s[k] / alvo[k] - 1)
            row["max_desvio_%"] = max(abs(row[f"{k}_desvio_%"]) for k in alvo)
            rows.append(row)
            (WORK).mkdir(parents=True, exist_ok=True)
            (WORK / f"{row['cenario']}.lin").write_text(linha_lin(cfg, cabo, conds), encoding="latin1")
            print(f"{row['cenario']:16s} max desvio {row['max_desvio_%']:5.2f} %  " +
                  "  ".join(f"{k} {row[f'{k}_desvio_%']:+.2f}" for k in alvo))
    out = RAIZ / "validacao_lcc.csv"
    df = pd.DataFrame(rows)
    if out.exists():
        old = pd.read_csv(out)
        df = pd.concat([old[~old.cenario.isin(df.cenario)], df])
    df.round(5).to_csv(out, index=False)


if __name__ == "__main__":
    main(sys.argv[1:] or ["CSH6", "CSH2", "CST4", "CSH7"])
